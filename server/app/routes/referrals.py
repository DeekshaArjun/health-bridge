"""Closed-loop referral creation, tracking, and dual-confirmation endpoints (Phase 7)."""

from flask import Blueprint, g, request

from app.auth.decorators import require_roles
from app.services.referral_service import (
    cancel_referral,
    create_referral_with_consent,
    get_referral_detail,
    provider_accept_referral,
    provider_decline_referral,
    provider_mark_delivered,
    recipient_confirm_received,
)
from app.services.user_service import list_scoped_referrals
from app.utils.responses import success_response

referrals_bp = Blueprint("referrals", __name__)


@referrals_bp.post("/referrals")
@require_roles("citizen", "health_worker")
def create_referral():
    """Create a referral only after valid consent, protected by Idempotency-Key."""
    payload = request.get_json(silent=True)
    idempotency_key = request.headers.get("Idempotency-Key")
    referral, created_now = create_referral_with_consent(
        g.current_user, payload, idempotency_key
    )
    return success_response(referral, status_code=201 if created_now else 200)


@referrals_bp.get("/referrals")
@require_roles("citizen", "provider", "health_worker", "admin")
def get_referrals():
    """List referrals strictly scoped to caller role, ownership, or providerId."""
    items, next_cursor = list_scoped_referrals(g.current_user, request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@referrals_bp.get("/referrals/<string:referral_id>")
@require_roles("citizen", "provider", "health_worker", "admin")
def get_referral(referral_id: str):
    """Retrieve a single permitted referral with status timeline and confirmations."""
    return success_response(get_referral_detail(g.current_user, referral_id))


@referrals_bp.post("/referrals/<string:referral_id>/accept")
@require_roles("provider", "admin")
def accept_referral(referral_id: str):
    """Assigned provider or platform admin accepts a referral."""
    payload = request.get_json(silent=True)
    return success_response(provider_accept_referral(g.current_user, referral_id, payload))


@referrals_bp.post("/referrals/<string:referral_id>/decline")
@require_roles("provider", "admin")
def decline_referral(referral_id: str):
    """Assigned provider or platform admin declines a referral."""
    payload = request.get_json(silent=True)
    return success_response(provider_decline_referral(g.current_user, referral_id, payload))


@referrals_bp.post("/referrals/<string:referral_id>/mark-delivered")
@require_roles("provider", "admin")
def mark_delivered(referral_id: str):
    """Assigned provider or platform admin marks assistance delivered, awaiting recipient confirmation."""
    return success_response(provider_mark_delivered(g.current_user, referral_id))


@referrals_bp.post("/referrals/<string:referral_id>/confirm-received")
@require_roles("citizen", "health_worker")
def confirm_received(referral_id: str):
    """Citizen or assigned health worker confirms receipt to close the referral."""
    return success_response(recipient_confirm_received(g.current_user, referral_id))


@referrals_bp.post("/referrals/<string:referral_id>/cancel")
@require_roles("citizen", "health_worker", "admin")
def cancel_existing_referral(referral_id: str):
    """Cancel an eligible pre-delivery referral."""
    return success_response(cancel_referral(g.current_user, referral_id))
