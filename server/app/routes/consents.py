"""Explicit referral consent endpoints (Phase 7)."""

from flask import Blueprint, g, request

from app.auth.decorators import require_roles
from app.services.referral_service import (
    grant_consent,
    list_user_consents,
    withdraw_user_consent,
)
from app.utils.responses import success_response
from app.validation.validators import validate_pagination_params

consents_bp = Blueprint("consents", __name__)


@consents_bp.get("/consents")
@require_roles("citizen")
def get_consents():
    """List the authenticated citizen's consent records."""
    limit = validate_pagination_params(request.args.get("limit"))
    cursor = request.args.get("cursor") or None
    items, next_cursor = list_user_consents(g.current_user, limit=limit, cursor=cursor)
    return success_response(items, meta={"nextCursor": next_cursor})


@consents_bp.post("/consents")
@require_roles("citizen", "health_worker")
def create_consent():
    """Record explicit consent for a specific need and provider."""
    payload = request.get_json(silent=True)
    consent = grant_consent(g.current_user, payload)
    return success_response(consent, status_code=201)


@consents_bp.post("/consents/<string:consent_id>/withdraw")
@require_roles("citizen")
def withdraw_consent(consent_id: str):
    """Withdraw consent for future referral sharing."""
    consent = withdraw_user_consent(g.current_user, consent_id)
    return success_response(consent)
