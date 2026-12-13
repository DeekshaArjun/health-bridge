"""Service logic for citizen benefit receipt and feedback on schemes and providers."""

from app.models.constants import FEEDBACK_OUTCOME_STATUSES, FEEDBACK_TARGET_TYPES
from app.repositories.confirmations_repo import AuditLogsRepository, BenefitFeedbackRepository
from app.repositories.providers_repo import ProvidersRepository
from app.repositories.schemes_repo import SchemesRepository
from app.utils.errors import ValidationError
from app.utils.responses import get_request_id
from app.validation.validators import reject_unexpected_fields, validate_pagination_params


def _pick_target_name(record: dict) -> str:
    name = record.get("name")
    if isinstance(name, dict):
        return str(name.get("en") or name.get("kn") or "").strip() or "Record"
    return str(name or "Record").strip()


def submit_benefit_feedback(current_user: dict, payload: dict) -> dict:
    """Record citizen confirmation/feedback on receiving assistance from a scheme or provider."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    allowed = {"targetType", "targetId", "outcomeStatus", "rating", "comment"}
    reject_unexpected_fields(payload, allowed)

    target_type = payload.get("targetType")
    if target_type not in FEEDBACK_TARGET_TYPES:
        raise ValidationError("targetType must be 'scheme' or 'provider'.")

    target_id = str(payload.get("targetId") or "").strip()
    if not target_id:
        raise ValidationError("targetId is required.")

    outcome_status = payload.get("outcomeStatus")
    if outcome_status not in FEEDBACK_OUTCOME_STATUSES:
        raise ValidationError("outcomeStatus must be 'received', 'applied_pending', or 'facing_issue'.")

    rating = payload.get("rating")
    if rating is not None:
        if isinstance(rating, bool) or not isinstance(rating, int) or not (1 <= rating <= 5):
            raise ValidationError("rating must be an integer between 1 and 5.")

    raw_comment = payload.get("comment")
    comment = str(raw_comment).strip() if raw_comment is not None else None
    if comment == "":
        comment = None
    if comment and len(comment) > 400:
        raise ValidationError("comment must be 400 characters or fewer.")

    if target_type == "scheme":
        target = SchemesRepository().get_or_404(target_id, "Scheme not found.")
    else:
        target = ProvidersRepository().get_or_404(target_id, "Provider not found.")

    record = {
        "userId": current_user["id"],
        "targetType": target_type,
        "targetId": target["id"],
        "targetName": _pick_target_name(target),
        "outcomeStatus": outcome_status,
        "receivedBenefit": outcome_status == "received",
        "rating": rating,
        "comment": comment,
    }
    created = BenefitFeedbackRepository().create_feedback(record)
    AuditLogsRepository().record(
        actor_id=current_user["id"],
        action="feedback.create",
        resource_type=target_type,
        resource_id=target["id"],
        request_id=get_request_id(),
    )
    return created


def list_benefit_feedback(current_user: dict, query_params) -> tuple[list[dict], str | None]:
    """List feedback scoped to the caller, or all records for admins."""
    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    repo = BenefitFeedbackRepository()

    if current_user.get("role") == "admin":
        target_type = query_params.get("targetType") or None
        if target_type and target_type not in FEEDBACK_TARGET_TYPES:
            raise ValidationError("Invalid targetType filter.")
        outcome_status = query_params.get("outcomeStatus") or None
        if outcome_status and outcome_status not in FEEDBACK_OUTCOME_STATUSES:
            raise ValidationError("Invalid outcomeStatus filter.")
        return repo.list_all(
            target_type=target_type,
            outcome_status=outcome_status,
            limit=limit,
            cursor=cursor,
        )

    return repo.list_for_user(current_user["id"], limit=limit, cursor=cursor)
