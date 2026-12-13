"""Service logic for user profiles and role-scoped dashboard reads."""

from flask import current_app

from app.integrations.supabase_client import get_supabase_client
from app.models.categories import MYSURU_LOCALITIES
from app.models.constants import LANGUAGES
from app.repositories.needs_repo import NeedsRepository
from app.repositories.providers_repo import ProvidersRepository
from app.repositories.referrals_repo import ReferralsRepository
from app.repositories.schemes_repo import SchemesRepository
from app.repositories.users_repo import UsersRepository
from app.utils.errors import ConflictError, ForbiddenError, ValidationError
from app.validation.validators import (
    reject_unexpected_fields,
    validate_pagination_params,
    validate_user_profile_patch,
)

PUBLIC_USER_FIELDS = (
    "id",
    "displayName",
    "email",
    "phone",
    "role",
    "providerId",
    "preferredLanguage",
    "district",
    "locality",
    "status",
    "createdAt",
    "updatedAt",
)


def sanitize_user_profile(user: dict) -> dict:
    """Return only permitted user profile fields."""
    profile = {field: user.get(field) for field in PUBLIC_USER_FIELDS if field in user or field in ("phone", "locality")}
    profile["uid"] = user["id"]
    return profile


def update_current_user_profile(current_user: dict, payload: dict) -> dict:
    updates = validate_user_profile_patch(payload)
    updated = UsersRepository().update_profile(current_user["id"], updates)
    return sanitize_user_profile(updated)


def register_citizen_account(payload: dict) -> dict:
    """Create a confirmed citizen or admin account in Supabase Auth and persist settings in public.users."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    reject_unexpected_fields(
        payload,
        {
            "email",
            "password",
            "displayName",
            "preferredLanguage",
            "locality",
            "accountType",
        },
    )

    email = str(payload.get("email") or "").strip().lower()
    password = str(payload.get("password") or "")
    display_name = str(payload.get("displayName") or "").strip()
    preferred_language = payload.get("preferredLanguage") or "en"
    locality = payload.get("locality") or None
    account_type = payload.get("accountType") or "citizen"

    if account_type not in ("citizen", "admin"):
        raise ValidationError("accountType must be 'citizen' or 'admin'.")
    if not email or "@" not in email or "." not in email.split("@")[-1]:
        raise ValidationError("A valid email address is required.")
    if len(password) < 6:
        raise ValidationError("Password must be at least 6 characters.")
    if not display_name:
        raise ValidationError("displayName is required.")
    if preferred_language not in LANGUAGES:
        raise ValidationError("preferredLanguage must be 'en' or 'kn'.")
    if locality is not None and locality not in MYSURU_LOCALITIES:
        raise ValidationError("Invalid Mysuru locality.")

    admin_creator = current_app.config.get("AUTH_ADMIN_CREATOR")
    if admin_creator is not None:
        uid = admin_creator(
            email=email,
            password=password,
            display_name=display_name,
            preferred_language=preferred_language,
            locality=locality,
            role=account_type,
        )
    else:
        sb = get_supabase_client()
        try:
            res = sb.auth.admin.create_user(
                {
                    "email": email,
                    "password": password,
                    "email_confirm": True,
                    "user_metadata": {
                        "display_name": display_name,
                        "preferred_language": preferred_language,
                        "locality": locality,
                    },
                    "app_metadata": {"role": account_type},
                }
            )
            uid = res.user.id
        except Exception as exc:
            msg = str(exc)
            if "already" in msg.lower() or "registered" in msg.lower() or "exists" in msg.lower():
                raise ConflictError("An account with this email already exists.") from exc
            raise ValidationError(msg or "Unable to register user.") from exc

    user = UsersRepository().get_or_create_citizen(
        uid=uid,
        email=email,
        display_name=display_name,
        trusted_role=account_type,
        preferred_language=preferred_language,
        locality=locality,
    )
    return sanitize_user_profile(user)


def list_scoped_needs(current_user: dict, query_params) -> tuple[list[dict], str | None]:
    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    role = current_user.get("role")
    repo = NeedsRepository()

    if role == "citizen":
        return repo.list_for_user(current_user["id"], limit=limit, cursor=cursor)
    if role == "health_worker":
        return repo.list_for_worker(current_user["id"], limit=limit, cursor=cursor)
    if role == "admin":
        return repo.list_all(limit=limit, cursor=cursor)
    raise ForbiddenError("Providers cannot access raw needs screening records.")


def list_scoped_referrals(current_user: dict, query_params) -> tuple[list[dict], str | None]:
    from app.services.referral_service import attach_referral_decision_notes, sanitize_referral_for_role

    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    role = current_user.get("role")
    repo = ReferralsRepository()

    if role == "citizen":
        items, next_cursor = repo.list_for_citizen(current_user["id"], limit=limit, cursor=cursor)
        return [attach_referral_decision_notes(item)[0] for item in items], next_cursor
    if role == "provider":
        provider_id = current_user.get("providerId")
        if not provider_id:
            raise ForbiddenError("Provider account is not linked to an organization.")
        items, next_cursor = repo.list_for_provider(provider_id, limit=limit, cursor=cursor)
        return [sanitize_referral_for_role(item, role) for item in items], next_cursor
    if role == "health_worker":
        items, next_cursor = repo.list_for_worker(current_user["id"], limit=limit, cursor=cursor)
        return [attach_referral_decision_notes(item)[0] for item in items], next_cursor
    if role == "admin":
        items, next_cursor = repo.list_all(limit=limit, cursor=cursor)
        return [attach_referral_decision_notes(item)[0] for item in items], next_cursor
    raise ForbiddenError("Unsupported user role.")


def get_admin_overview() -> dict:
    """Return lightweight operational counts for the admin role check."""
    schemes, _ = SchemesRepository().list_public_schemes(include_demo=True, limit=50)
    providers, _ = ProvidersRepository().list_public_providers(include_demo=True, limit=50)
    referrals, _ = ReferralsRepository().list_all(limit=50)
    return {
        "counts": {
            "activeSchemesSampled": len(schemes),
            "activeProvidersSampled": len(providers),
            "referralsSampled": len(referrals),
        }
    }
