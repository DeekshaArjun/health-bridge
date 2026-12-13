"""Consent and closed-loop referral business logic (Phase 7)."""

from app.models.constants import REFERRAL_STATUSES
from app.repositories.confirmations_repo import AuditLogsRepository, ConfirmationsRepository
from app.repositories.consents_repo import ConsentsRepository
from app.repositories.needs_repo import NeedsRepository
from app.repositories.providers_repo import ProvidersRepository
from app.repositories.referrals_repo import ReferralEventsRepository, ReferralsRepository
from app.repositories.users_repo import UsersRepository
from app.utils.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.utils.responses import get_request_id
from app.validation.validators import reject_unexpected_fields, validate_need_payload

ALLOWED_SHARED_FIELDS = {
    "category",
    "locality",
    "urgency",
    "foodSupportType",
    "householdSize",
    "medicineSupportType",
    "hasDoctorPrescription",
    "displayName",
    "phone",
}


def _can_access_need(current_user: dict, need: dict) -> bool:
    role = current_user.get("role")
    uid = current_user.get("id")
    if role == "admin":
        return True
    if need.get("userId") == uid:
        return True
    if role == "health_worker" and uid in (need.get("assignedWorkerIds") or []):
        return True
    return False


def _can_access_referral(current_user: dict, referral: dict) -> bool:
    role = current_user.get("role")
    uid = current_user.get("id")
    if role == "admin":
        return True
    if role == "citizen" and referral.get("userId") == uid:
        return True
    if role == "provider" and referral.get("providerId") == current_user.get("providerId"):
        return True
    if role == "health_worker" and uid in (referral.get("assignedWorkerIds") or []):
        return True
    return False


def create_need_assessment(current_user: dict, payload: dict) -> dict:
    """Validate and persist a citizen or worker-assisted food/medicine need."""
    role = current_user.get("role")
    uid = current_user.get("id")
    is_worker = role == "health_worker"

    validated = validate_need_payload(payload, allow_citizen_id=is_worker)
    target_user_id = uid
    assigned_workers: list[str] = []

    if is_worker:
        citizen_id = (payload.get("citizenId") or "").strip()
        if not citizen_id:
            raise ValidationError("citizenId is required when a health worker submits an assessment.")
        citizen = UsersRepository().get_by_id(citizen_id)
        if not citizen or citizen.get("role") != "citizen":
            raise ValidationError("Target citizen account was not found.")
        target_user_id = citizen_id
        assigned_workers = [uid]

    urgency = (validated.get("answers") or {}).get("urgency")
    priority = "high" if urgency == "immediate" else "normal"

    record = {
        "userId": target_user_id,
        "category": validated["category"],
        "district": validated["district"],
        "locality": validated["locality"],
        "answers": validated["answers"],
        "priority": priority,
        "assignedWorkerIds": assigned_workers,
        "createdBy": uid,
        "status": "active",
    }
    return NeedsRepository().create_need(record)


def get_need_detail(current_user: dict, need_id: str) -> dict:
    need = NeedsRepository().get_or_404(need_id, "Need assessment not found.")
    if not _can_access_need(current_user, need):
        raise NotFoundError("Need assessment not found.")
    return need


def list_user_consents(current_user: dict, limit: int = 20, cursor: str | None = None):
    return ConsentsRepository().list_for_user(current_user["id"], limit=limit, cursor=cursor)


def grant_consent(current_user: dict, payload: dict) -> dict:
    """Record explicit consent for a specific need and provider."""
    allowed = {"needId", "providerId", "purpose", "sharedFields"}
    reject_unexpected_fields(payload, allowed)

    need_id = payload.get("needId")
    provider_id = payload.get("providerId")
    purpose = (payload.get("purpose") or "").strip()
    shared_fields = payload.get("sharedFields")

    if not need_id or not provider_id or not purpose:
        raise ValidationError("needId, providerId, and purpose are required.")
    if not isinstance(shared_fields, list) or not shared_fields:
        raise ValidationError("At least one shared field must be explicitly consented to.")

    invalid_fields = sorted(set(shared_fields) - ALLOWED_SHARED_FIELDS)
    if invalid_fields:
        raise ValidationError(
            "One or more sharedFields are not permitted.",
            details=[{"field": f, "reason": "Field cannot be shared."} for f in invalid_fields],
        )

    need = NeedsRepository().get_or_404(need_id, "Need assessment not found.")
    if not _can_access_need(current_user, need):
        raise NotFoundError("Need assessment not found.")

    provider = ProvidersRepository().get_or_404(provider_id, "Provider not found.")
    if not provider.get("active") or provider.get("verificationStatus") == "rejected":
        raise ValidationError("Selected provider is inactive or unavailable for referrals.")

    return ConsentsRepository().create_consent(
        {
            "userId": need["userId"],
            "needId": need_id,
            "providerId": provider_id,
            "purpose": purpose,
            "sharedFields": list(dict.fromkeys(shared_fields)),
            "status": "granted",
            "recordedBy": current_user["id"],
        }
    )


def withdraw_user_consent(current_user: dict, consent_id: str) -> dict:
    consent = ConsentsRepository().get_or_404(consent_id, "Consent record not found.")
    if consent.get("userId") != current_user["id"]:
        raise NotFoundError("Consent record not found.")
    if consent.get("status") == "withdrawn":
        return consent
    return ConsentsRepository().withdraw_consent(consent_id)


def _build_consented_summary(need: dict, citizen: dict | None, shared_fields: list[str]) -> dict:
    """Extract ONLY the fields explicitly consented to—never expose raw screening answers."""
    answers = need.get("answers") or {}
    summary = {}
    for field in shared_fields:
        if field == "category":
            summary["category"] = need.get("category")
        elif field == "locality":
            summary["locality"] = need.get("locality") or need.get("district")
        elif field in (
            "urgency",
            "foodSupportType",
            "householdSize",
            "medicineSupportType",
            "hasDoctorPrescription",
        ):
            if field in answers:
                summary[field] = answers[field]
        elif field == "displayName" and citizen:
            summary["displayName"] = citizen.get("displayName")
        elif field == "phone" and citizen and citizen.get("phone"):
            summary["phone"] = citizen.get("phone")
    return summary


def create_referral_with_consent(
    current_user: dict,
    payload: dict,
    idempotency_key: str | None,
) -> tuple[dict, bool]:
    """Create a consent-verified, idempotent referral. Returns (referral, created_now)."""
    if not idempotency_key or not idempotency_key.strip():
        raise ValidationError("Idempotency-Key header is required to prevent duplicate referrals.")
    key = idempotency_key.strip()

    allowed = {"needId", "providerId", "consentId"}
    reject_unexpected_fields(payload, allowed)
    need_id = payload.get("needId")
    provider_id = payload.get("providerId")
    consent_id = payload.get("consentId")
    if not need_id or not provider_id or not consent_id:
        raise ValidationError("needId, providerId, and consentId are required.")

    need = NeedsRepository().get_or_404(need_id, "Need assessment not found.")
    if not _can_access_need(current_user, need):
        raise NotFoundError("Need assessment not found.")

    ref_repo = ReferralsRepository()
    existing = ref_repo.get_by_idempotency_key(need["userId"], key)
    if existing is not None:
        return existing, False

    provider = ProvidersRepository().get_or_404(provider_id, "Provider not found.")
    if not provider.get("active") or provider.get("verificationStatus") == "rejected":
        raise ValidationError("Selected provider is not accepting referrals.")

    consent = ConsentsRepository().get_or_404(consent_id, "Consent record not found.")
    if (
        consent.get("status") != "granted"
        or consent.get("userId") != need["userId"]
        or consent.get("needId") != need_id
        or consent.get("providerId") != provider_id
    ):
        raise ForbiddenError("Valid explicit consent for this need and provider is required.")

    citizen = UsersRepository().get_by_id(need["userId"])
    shared_summary = _build_consented_summary(need, citizen, consent.get("sharedFields") or [])

    referral = ref_repo.create_referral(
        {
            "userId": need["userId"],
            "needId": need_id,
            "providerId": provider_id,
            "providerName": provider.get("name"),
            "providerIsDemo": bool(provider.get("isDemo", False)),
            "consentId": consent_id,
            "category": need["category"],
            "district": need.get("district", "Mysuru"),
            "sharedFields": consent.get("sharedFields") or [],
            "sharedSummary": shared_summary,
            "idempotencyKey": key,
            "assignedWorkerIds": need.get("assignedWorkerIds") or [],
            "createdBy": current_user["id"],
        },
        actor_id=current_user["id"],
        actor_role=current_user["role"],
    )
    return referral, True


def sanitize_referral_for_role(referral: dict, role: str) -> dict:
    """Return minimum necessary referral fields for providers."""
    if role != "provider":
        return dict(referral)
    allowed_keys = (
        "id",
        "providerId",
        "providerName",
        "providerIsDemo",
        "category",
        "district",
        "status",
        "sharedFields",
        "sharedSummary",
        "createdAt",
        "updatedAt",
        "acceptedAt",
        "declinedAt",
        "deliveredAt",
        "completedAt",
    )
    return {k: referral[k] for k in allowed_keys if k in referral}


def attach_referral_decision_notes(referral: dict) -> dict:
    """Attach latest admin/provider accept verification note or rejection message."""
    events, _ = ReferralEventsRepository().list_for_referral(referral["id"])
    rejection_reason = None
    verification_note = None
    for ev in events:
        if ev.get("eventType") == "DECLINED" and ev.get("note"):
            rejection_reason = ev["note"]
        elif ev.get("eventType") == "ACCEPTED" and ev.get("note"):
            verification_note = ev["note"]
    enriched = dict(referral)
    enriched["rejectionReason"] = rejection_reason
    enriched["verificationNote"] = verification_note
    return enriched, events


def get_referral_detail(current_user: dict, referral_id: str) -> dict:
    referral = ReferralsRepository().get_or_404(referral_id, "Referral not found.")
    if not _can_access_referral(current_user, referral):
        raise NotFoundError("Referral not found.")

    confirmations = ConfirmationsRepository().list_for_referral(referral_id)
    provider = ProvidersRepository().get_by_id(referral["providerId"])

    role = current_user.get("role", "")
    result = sanitize_referral_for_role(referral, role)
    enriched_notes, events = attach_referral_decision_notes(referral)
    if role != "provider":
        result["rejectionReason"] = enriched_notes["rejectionReason"]
        result["verificationNote"] = enriched_notes["verificationNote"]
    result["events"] = events
    result["confirmations"] = confirmations
    if provider:
        result["provider"] = {
            "id": provider["id"],
            "name": provider.get("name"),
            "locality": provider.get("locality"),
            "district": provider.get("district"),
            "address": provider.get("address"),
            "isDemo": bool(provider.get("isDemo", False)),
            "verificationStatus": provider.get("verificationStatus"),
        }
    return result


def _assert_assigned_provider(current_user: dict, referral: dict) -> None:
    role = current_user.get("role")
    if role == "admin":
        return
    if role != "provider":
        raise ForbiddenError("Only the assigned provider or an admin can perform this action.")
    if referral.get("providerId") != current_user.get("providerId"):
        raise ForbiddenError("You can only manage referrals assigned to your organization.")


def provider_accept_referral(
    current_user: dict,
    referral_id: str,
    payload: dict | None = None,
) -> dict:
    ref_repo = ReferralsRepository()
    referral = ref_repo.get_or_404(referral_id, "Referral not found.")
    _assert_assigned_provider(current_user, referral)

    role = current_user.get("role")
    note = None
    if role == "admin":
        if not isinstance(payload, dict) or payload.get("verifiedGenuine") is not True:
            raise ValidationError(
                "Admin must verify that the referral details and consent are genuine before accepting."
            )
        consent = ConsentsRepository().get_by_id(referral.get("consentId") or "")
        if not consent or consent.get("status") != "granted":
            raise ConflictError(
                "Cannot accept referral because citizen consent is missing or withdrawn."
            )
        custom_note = str(payload.get("verificationNote") or "").strip()[:200]
        note = custom_note or "Details verified as genuine by admin."

    updated = ref_repo.transition_status(
        referral_id=referral_id,
        next_status="ACCEPTED",
        actor_id=current_user["id"],
        actor_role=role,
        extra_updates={"acceptedAt": ref_repo.utc_now_iso()},
        note=note,
    )
    if role == "admin":
        AuditLogsRepository().record(
            actor_id=current_user["id"],
            action="referral.admin_verified_accept",
            resource_type="referral",
            resource_id=referral_id,
            request_id=get_request_id(),
        )
    updated["verificationNote"] = note
    return updated


def provider_decline_referral(current_user: dict, referral_id: str, payload: dict | None) -> dict:
    ref_repo = ReferralsRepository()
    referral = ref_repo.get_or_404(referral_id, "Referral not found.")
    _assert_assigned_provider(current_user, referral)

    role = current_user.get("role")
    reason = None
    if isinstance(payload, dict) and payload.get("reason") is not None:
        reason = str(payload["reason"]).strip()[:200] or None

    if role == "admin" and not reason:
        raise ValidationError(
            "Please provide a rejection message explaining why this referral was rejected."
        )

    updated = ref_repo.transition_status(
        referral_id=referral_id,
        next_status="DECLINED",
        actor_id=current_user["id"],
        actor_role=role,
        extra_updates={"declinedAt": ref_repo.utc_now_iso()},
        note=reason,
    )
    if role == "admin":
        AuditLogsRepository().record(
            actor_id=current_user["id"],
            action="referral.admin_rejected",
            resource_type="referral",
            resource_id=referral_id,
            request_id=get_request_id(),
        )
    updated["rejectionReason"] = reason
    return updated


def provider_mark_delivered(current_user: dict, referral_id: str) -> dict:
    ref_repo = ReferralsRepository()
    referral = ref_repo.get_or_404(referral_id, "Referral not found.")
    _assert_assigned_provider(current_user, referral)

    updated = ref_repo.transition_status(
        referral_id=referral_id,
        next_status="DELIVERED_PENDING_CONFIRMATION",
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        extra_updates={"deliveredAt": ref_repo.utc_now_iso()},
    )
    ConfirmationsRepository().record_confirmation(
        referral_id=referral_id,
        confirmed_by=current_user["id"],
        confirmation_type="provider_delivery",
    )
    return updated


def recipient_confirm_received(current_user: dict, referral_id: str) -> dict:
    ref_repo = ReferralsRepository()
    referral = ref_repo.get_or_404(referral_id, "Referral not found.")
    role = current_user.get("role")
    uid = current_user.get("id")

    is_owner = role == "citizen" and referral.get("userId") == uid
    is_assigned_worker = role == "health_worker" and uid in (referral.get("assignedWorkerIds") or [])
    if not (is_owner or is_assigned_worker):
        raise ForbiddenError("Only the citizen or an assigned health worker can confirm receipt.")

    if referral.get("status") != "DELIVERED_PENDING_CONFIRMATION":
        raise ConflictError(
            "Receipt can only be confirmed after the provider records delivery."
        )

    conf_repo = ConfirmationsRepository()
    existing_confirmations = conf_repo.list_for_referral(referral_id)
    has_provider_delivery = any(
        c.get("confirmationType") == "provider_delivery" for c in existing_confirmations
    )
    if not has_provider_delivery:
        raise ConflictError("Provider delivery confirmation is required before completion.")

    conf_repo.record_confirmation(
        referral_id=referral_id,
        confirmed_by=uid,
        confirmation_type="recipient_received",
    )
    return ref_repo.transition_status(
        referral_id=referral_id,
        next_status="COMPLETED",
        actor_id=uid,
        actor_role=role,
        extra_updates={"completedAt": ref_repo.utc_now_iso()},
    )


def cancel_referral(current_user: dict, referral_id: str) -> dict:
    ref_repo = ReferralsRepository()
    referral = ref_repo.get_or_404(referral_id, "Referral not found.")
    role = current_user.get("role")
    uid = current_user.get("id")

    is_owner = role == "citizen" and referral.get("userId") == uid
    is_assigned_worker = role == "health_worker" and uid in (referral.get("assignedWorkerIds") or [])
    if not (is_owner or is_assigned_worker or role == "admin"):
        raise ForbiddenError("You are not authorized to cancel this referral.")

    if referral.get("status") not in REFERRAL_STATUSES:
        raise ValidationError("Unknown referral status.")

    return ref_repo.transition_status(
        referral_id=referral_id,
        next_status="CANCELLED",
        actor_id=uid,
        actor_role=role,
    )
