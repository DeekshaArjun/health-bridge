"""Admin catalogue management, verification, referral oversight, and audit logging."""

from app.models.categories import DEFAULT_DISTRICT, MYSURU_LOCALITIES, is_known_category
from app.models.constants import (
    PROVIDER_AVAILABILITY_STATUSES,
    PROVIDER_VERIFICATION_STATUSES,
    SCHEME_COVERAGES,
    SCHEME_VERIFICATION_STATUSES,
)
from app.repositories.confirmations_repo import AuditLogsRepository
from app.repositories.consents_repo import ConsentsRepository
from app.repositories.needs_repo import NeedsRepository
from app.repositories.providers_repo import ProvidersRepository
from app.repositories.referrals_repo import ReferralsRepository
from app.repositories.schemes_repo import SchemesRepository
from app.repositories.users_repo import UsersRepository
from app.utils.errors import ValidationError
from app.utils.responses import get_request_id
from app.validation.validators import (
    reject_unexpected_fields,
    validate_coordinates,
    validate_http_url,
    validate_pagination_params,
    validate_provider_record,
    validate_scheme_record,
)

SCHEME_MUTABLE_FIELDS = {
    "slug",
    "name",
    "department",
    "category",
    "description",
    "authoritativeCriteriaText",
    "eligibilityRules",
    "benefits",
    "requiredDocuments",
    "applicationSteps",
    "officialUrl",
    "sourceTitle",
    "lastVerifiedAt",
    "verificationStatus",
    "active",
    "coverage",
    "districts",
    "isDemo",
}

PROVIDER_MUTABLE_FIELDS = {
    "slug",
    "name",
    "description",
    "categories",
    "address",
    "district",
    "locality",
    "latitude",
    "longitude",
    "contactMethod",
    "availabilityStatus",
    "availabilityUpdatedAt",
    "verificationStatus",
    "verificationNote",
    "verificationSource",
    "isDemo",
    "active",
}


def _normalize_bilingual(value, field_name: str, required: bool = True):
    if value is None:
        if required:
            raise ValidationError(f"{field_name} is required.")
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        if required and not cleaned:
            raise ValidationError(f"{field_name} cannot be empty.")
        return {"en": cleaned, "kn": cleaned} if cleaned else None
    if isinstance(value, dict):
        en_val = str(value.get("en") or "").strip()
        kn_val = str(value.get("kn") or en_val).strip()
        if required and not (en_val or kn_val):
            raise ValidationError(f"{field_name} must include English or Kannada text.")
        return {"en": en_val or kn_val, "kn": kn_val or en_val}
    raise ValidationError(f"{field_name} must be a string or bilingual object.")


def get_admin_dashboard_overview() -> dict:
    """Compute operational counts for the Admin Dashboard (no charts, no PII)."""
    schemes, _ = SchemesRepository().list_admin_schemes(limit=50)
    providers, _ = ProvidersRepository().list_admin_providers(limit=50)
    referrals, _ = ReferralsRepository().list_all(limit=50)

    verified_schemes = sum(
        1 for s in schemes if s.get("verificationStatus") == "verified" and not s.get("isDemo")
    )
    demo_schemes = sum(1 for s in schemes if s.get("isDemo"))
    verified_providers = sum(
        1 for p in providers if p.get("verificationStatus") == "verified" and not p.get("isDemo")
    )
    demo_providers = sum(1 for p in providers if p.get("isDemo"))

    return {
        "counts": {
            "totalSchemes": len(schemes),
            "verifiedSchemes": verified_schemes,
            "demoOrUnverifiedSchemes": demo_schemes,
            "totalProviders": len(providers),
            "verifiedProviders": verified_providers,
            "demoProviders": demo_providers,
            "totalReferrals": len(referrals),
            "referralsSampled": len(referrals),
            "activeReferrals": sum(
                1 for r in referrals if r.get("status") in ("SENT", "ACCEPTED", "DELIVERED_PENDING_CONFIRMATION")
            ),
            "completedReferrals": sum(1 for r in referrals if r.get("status") == "COMPLETED"),
        }
    }


def list_admin_schemes(query_params) -> tuple[list[dict], str | None]:
    category = query_params.get("category") or None
    if category and not is_known_category(category):
        raise ValidationError("Unknown assistance category.")
    verification_status = query_params.get("verificationStatus") or None
    if verification_status and verification_status not in SCHEME_VERIFICATION_STATUSES:
        raise ValidationError("Invalid verificationStatus filter.")
    raw_active = query_params.get("active")
    active_only = None
    if raw_active in ("true", "false"):
        active_only = raw_active == "true"

    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    search_text = (query_params.get("q") or "").strip() or None

    return SchemesRepository().list_admin_schemes(
        category=category,
        verification_status=verification_status,
        search_text=search_text,
        active_only=active_only,
        limit=limit,
        cursor=cursor,
    )


def create_admin_scheme(current_user: dict, payload: dict) -> dict:
    reject_unexpected_fields(payload, SCHEME_MUTABLE_FIELDS)
    repo = SchemesRepository()

    record = {
        "name": _normalize_bilingual(payload.get("name"), "name"),
        "department": _normalize_bilingual(payload.get("department"), "department"),
        "category": payload.get("category"),
        "description": _normalize_bilingual(payload.get("description"), "description"),
        "authoritativeCriteriaText": str(payload.get("authoritativeCriteriaText") or "").strip(),
        "eligibilityRules": payload.get("eligibilityRules", []),
        "benefits": payload.get("benefits", []),
        "requiredDocuments": payload.get("requiredDocuments", []),
        "applicationSteps": payload.get("applicationSteps", []),
        "officialUrl": validate_http_url(payload.get("officialUrl"), "officialUrl"),
        "sourceTitle": str(payload.get("sourceTitle") or "").strip(),
        "lastVerifiedAt": payload.get("lastVerifiedAt") or repo.utc_now_iso(),
        "verificationStatus": payload.get("verificationStatus", "needs_review"),
        "active": payload.get("active", True),
        "coverage": payload.get("coverage", "district"),
        "districts": payload.get("districts") or [DEFAULT_DISTRICT],
        "isDemo": payload.get("isDemo", True),
    }
    if payload.get("slug"):
        record["slug"] = str(payload["slug"]).strip()

    validate_scheme_record(record)
    created = repo.create(record)
    AuditLogsRepository().record(
        actor_id=current_user["id"],
        action="scheme.create",
        resource_type="scheme",
        resource_id=created["id"],
        request_id=get_request_id(),
    )
    return created


def update_admin_scheme(current_user: dict, scheme_id: str, payload: dict) -> dict:
    reject_unexpected_fields(payload, SCHEME_MUTABLE_FIELDS)
    if not payload:
        raise ValidationError("At least one updatable scheme field is required.")

    repo = SchemesRepository()
    existing = repo.get_or_404(scheme_id, "Scheme not found.")

    merged = dict(existing)
    for key, value in payload.items():
        if key in ("name", "department", "description"):
            merged[key] = _normalize_bilingual(value, key)
        else:
            merged[key] = value

    if payload.get("verificationStatus") == "verified" and "lastVerifiedAt" not in payload:
        merged["lastVerifiedAt"] = repo.utc_now_iso()

    validate_scheme_record(merged)

    updates = {k: merged[k] for k in payload.keys()}
    if "lastVerifiedAt" in merged and payload.get("verificationStatus") == "verified":
        updates["lastVerifiedAt"] = merged["lastVerifiedAt"]

    updated = repo.update(existing["id"], updates)
    action = "scheme.deactivate" if payload.get("active") is False else "scheme.update"
    AuditLogsRepository().record(
        actor_id=current_user["id"],
        action=action,
        resource_type="scheme",
        resource_id=updated["id"],
        request_id=get_request_id(),
    )
    return updated


def list_admin_providers(query_params) -> tuple[list[dict], str | None]:
    category = query_params.get("category") or None
    if category and not is_known_category(category):
        raise ValidationError("Unknown assistance category.")
    locality = query_params.get("locality") or None
    if locality and locality not in MYSURU_LOCALITIES:
        raise ValidationError("Unknown Mysuru locality.")
    verification_status = query_params.get("verificationStatus") or None
    if verification_status and verification_status not in PROVIDER_VERIFICATION_STATUSES:
        raise ValidationError("Invalid provider verificationStatus filter.")
    raw_active = query_params.get("active")
    active_only = None
    if raw_active in ("true", "false"):
        active_only = raw_active == "true"

    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    search_text = (query_params.get("q") or "").strip() or None

    return ProvidersRepository().list_admin_providers(
        category=category,
        locality=locality,
        verification_status=verification_status,
        search_text=search_text,
        active_only=active_only,
        limit=limit,
        cursor=cursor,
    )


def create_admin_provider(current_user: dict, payload: dict) -> dict:
    reject_unexpected_fields(payload, PROVIDER_MUTABLE_FIELDS)
    repo = ProvidersRepository()

    lat, lng = validate_coordinates(payload.get("latitude"), payload.get("longitude"))
    locality = payload.get("locality")
    if locality and locality not in MYSURU_LOCALITIES:
        raise ValidationError("Invalid Mysuru locality.")

    record = {
        "name": _normalize_bilingual(payload.get("name"), "name"),
        "description": _normalize_bilingual(payload.get("description"), "description", required=False),
        "categories": payload.get("categories") or [],
        "address": str(payload.get("address") or "").strip(),
        "district": payload.get("district", DEFAULT_DISTRICT),
        "locality": locality or None,
        "latitude": lat,
        "longitude": lng,
        "contactMethod": payload.get("contactMethod"),
        "availabilityStatus": payload.get("availabilityStatus", "unknown"),
        "availabilityUpdatedAt": payload.get("availabilityUpdatedAt") or repo.utc_now_iso(),
        "verificationStatus": payload.get("verificationStatus", "pending"),
        "verificationNote": payload.get("verificationNote"),
        "verificationSource": payload.get("verificationSource"),
        "isDemo": payload.get("isDemo", True),
        "active": payload.get("active", True),
    }
    if payload.get("slug"):
        record["slug"] = str(payload["slug"]).strip()

    validate_provider_record(record)
    created = repo.create(record)
    AuditLogsRepository().record(
        actor_id=current_user["id"],
        action="provider.create",
        resource_type="provider",
        resource_id=created["id"],
        request_id=get_request_id(),
    )
    return created


def update_admin_provider(current_user: dict, provider_id: str, payload: dict) -> dict:
    reject_unexpected_fields(payload, PROVIDER_MUTABLE_FIELDS)
    if not payload:
        raise ValidationError("At least one updatable provider field is required.")

    repo = ProvidersRepository()
    existing = repo.get_or_404(provider_id, "Provider not found.")

    merged = dict(existing)
    for key, value in payload.items():
        if key == "name":
            merged[key] = _normalize_bilingual(value, "name")
        elif key == "description":
            merged[key] = _normalize_bilingual(value, "description", required=False)
        else:
            merged[key] = value

    if merged.get("locality") and merged["locality"] not in MYSURU_LOCALITIES:
        raise ValidationError("Invalid Mysuru locality.")
    if merged.get("availabilityStatus") not in PROVIDER_AVAILABILITY_STATUSES:
        raise ValidationError("Invalid availabilityStatus.")

    validate_provider_record(merged)

    updates = {k: merged[k] for k in payload.keys()}
    if "availabilityStatus" in payload and "availabilityUpdatedAt" not in payload:
        updates["availabilityUpdatedAt"] = repo.utc_now_iso()

    updated = repo.update(existing["id"], updates)
    action = (
        "provider.verify_status"
        if "verificationStatus" in payload
        else ("provider.deactivate" if payload.get("active") is False else "provider.update")
    )
    AuditLogsRepository().record(
        actor_id=current_user["id"],
        action=action,
        resource_type="provider",
        resource_id=updated["id"],
        request_id=get_request_id(),
    )
    return updated


def _batch_map_by_id(repo, ids: set[str]) -> dict[str, dict]:
    """Fetch multiple records by unique IDs in a single PostgREST IN query."""
    clean_ids = sorted(i for i in ids if i)
    if not clean_ids:
        return {}
    response = repo.db.table(repo.table_name).select("*").in_("id", clean_ids).execute()
    rows = getattr(response, "data", None) or []
    result = {}
    for row in rows:
        mapped = repo.from_db_row(row)
        if mapped and mapped.get("id"):
            result[mapped["id"]] = mapped
    return result


def list_admin_referrals(query_params) -> tuple[list[dict], str | None]:
    from app.models.constants import TABLES

    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    status = query_params.get("status") or None

    ref_repo = ReferralsRepository()
    items, next_cursor = ref_repo.list_all(limit=limit, cursor=cursor)
    if status:
        items = [r for r in items if r.get("status") == status]

    if not items:
        return [], next_cursor

    users_map = _batch_map_by_id(UsersRepository(), {r.get("userId") or "" for r in items})
    consents_map = _batch_map_by_id(ConsentsRepository(), {r.get("consentId") or "" for r in items})
    needs_map = _batch_map_by_id(NeedsRepository(), {r.get("needId") or "" for r in items})
    providers_map = _batch_map_by_id(ProvidersRepository(), {r.get("providerId") or "" for r in items})

    ref_ids = [r["id"] for r in items if r.get("id")]
    events_by_ref: dict[str, list[dict]] = {}
    if ref_ids:
        ev_res = (
            ref_repo.db.table(TABLES["referral_events"])
            .select("*")
            .in_("referral_id", ref_ids)
            .order("created_at")
            .execute()
        )
        for ev_row in getattr(ev_res, "data", None) or []:
            ev = ref_repo.from_db_row(ev_row)
            if ev and ev.get("referralId"):
                events_by_ref.setdefault(ev["referralId"], []).append(ev)

    enriched_items = []
    for ref in items:
        item = dict(ref)
        rejection_reason = None
        verification_note = None
        for ev in events_by_ref.get(ref.get("id") or "", []):
            if ev.get("eventType") == "DECLINED" and ev.get("note"):
                rejection_reason = ev["note"]
            elif ev.get("eventType") == "ACCEPTED" and ev.get("note"):
                verification_note = ev["note"]
        item["rejectionReason"] = rejection_reason
        item["verificationNote"] = verification_note

        citizen = users_map.get(ref.get("userId") or "") or {}
        consent = consents_map.get(ref.get("consentId") or "") or {}
        need = needs_map.get(ref.get("needId") or "") or {}
        provider = providers_map.get(ref.get("providerId") or "") or {}
        item["verificationContext"] = {
            "citizenName": citizen.get("displayName"),
            "citizenLocality": citizen.get("locality"),
            "citizenDistrict": citizen.get("district") or ref.get("district"),
            "consentStatus": consent.get("status") or "unknown",
            "consentPurpose": consent.get("purpose"),
            "consentGrantedAt": consent.get("grantedAt"),
            "needCategory": need.get("category") or ref.get("category"),
            "needLocality": need.get("locality"),
            "needPriority": need.get("priority"),
            "needStatus": need.get("status"),
            "providerVerificationStatus": provider.get("verificationStatus"),
            "providerLocality": provider.get("locality"),
            "providerAddress": provider.get("address"),
        }
        enriched_items.append(item)

    return enriched_items, next_cursor


def list_admin_audit_logs(query_params) -> tuple[list[dict], str | None]:
    limit = validate_pagination_params(query_params.get("limit"), default_limit=25)
    cursor = query_params.get("cursor") or None
    return AuditLogsRepository().list_recent(limit=limit, cursor=cursor)
