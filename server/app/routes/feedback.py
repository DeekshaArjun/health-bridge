"""Authenticated benefit receipt and feedback endpoints (/feedback)."""

from flask import Blueprint, g, request

from app.auth.decorators import require_auth
from app.services.feedback_service import list_benefit_feedback, submit_benefit_feedback
from app.utils.responses import success_response

feedback_bp = Blueprint("feedback", __name__)


@feedback_bp.get("/feedback")
@require_auth
def get_feedback():
    """List citizen feedback records (owner-scoped, or all for admins)."""
    items, next_cursor = list_benefit_feedback(g.current_user, request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@feedback_bp.post("/feedback")
@require_auth
def post_feedback():
    """Submit benefit receipt confirmation and feedback for a scheme or provider."""
    payload = request.get_json(silent=True)
    created = submit_benefit_feedback(g.current_user, payload)
    return success_response(created, status_code=201)
