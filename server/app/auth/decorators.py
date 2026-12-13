"""Authentication and role-based authorization decorators for Supabase JWTs."""

from functools import wraps
from flask import g, request

from app.integrations.supabase_client import verify_access_token
from app.repositories.users_repo import UsersRepository
from app.utils.errors import ForbiddenError, UnauthorizedError


def _extract_bearer_token() -> str:
    auth_header = request.headers.get("Authorization", "").strip()
    if not auth_header.startswith("Bearer "):
        raise UnauthorizedError("Missing or malformed Authorization Bearer token.")
    token = auth_header[7:].strip()
    if not token:
        raise UnauthorizedError("Authentication token is empty.")
    return token


def require_auth(fn):
    """Verify Supabase JWT and attach the trusted PostgreSQL user profile to flask.g."""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_bearer_token()
        decoded = verify_access_token(token)
        uid = decoded.get("sub") or decoded.get("uid")
        if not uid:
            raise UnauthorizedError("Token does not contain a valid user identity.")

        # Read role/providerId ONLY from server-managed app_metadata (never user_metadata or body)
        app_meta = decoded.get("app_metadata") or {}
        user_meta = decoded.get("user_metadata") or {}
        trusted_role = app_meta.get("role") or decoded.get("role")
        # Supabase JWT sets standard role='authenticated'; treat that as citizen unless app_metadata specifies otherwise
        if trusted_role == "authenticated":
            trusted_role = app_meta.get("role")

        trusted_provider_id = (
            app_meta.get("provider_id")
            or app_meta.get("providerId")
            or decoded.get("providerId")
        )
        display_name = (
            user_meta.get("display_name")
            or user_meta.get("displayName")
            or decoded.get("name")
        )
        preferred_language = (
            user_meta.get("preferred_language")
            or user_meta.get("preferredLanguage")
        )
        locality = user_meta.get("locality")

        user = UsersRepository().get_or_create_citizen(
            uid=uid,
            email=decoded.get("email"),
            display_name=display_name,
            trusted_role=trusted_role,
            trusted_provider_id=trusted_provider_id,
            preferred_language=preferred_language,
            locality=locality,
        )

        if user.get("status") == "disabled":
            raise ForbiddenError("This account is disabled.")

        g.current_user = user
        g.token_claims = decoded
        return fn(*args, **kwargs)

    return wrapper


def require_roles(*allowed_roles: str):
    """Enforce server-verified role membership for protected routes."""

    def decorator(fn):
        @wraps(fn)
        @require_auth
        def wrapper(*args, **kwargs):
            role = g.current_user.get("role")
            if role not in allowed_roles:
                raise ForbiddenError("You do not have permission to access this resource.")
            return fn(*args, **kwargs)

        return wrapper

    return decorator
