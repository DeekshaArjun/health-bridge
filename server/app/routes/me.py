"""Authenticated current-user profile endpoints (/me)."""

from flask import Blueprint, g, request

from app.auth.decorators import require_auth
from app.services.user_service import sanitize_user_profile, update_current_user_profile
from app.utils.responses import success_response

me_bp = Blueprint("me", __name__)


@me_bp.get("/me")
@require_auth
def get_me():
    """Return the authenticated user's trusted profile."""
    return success_response(sanitize_user_profile(g.current_user))


@me_bp.patch("/me")
@require_auth
def patch_me():
    """Update allowed profile preferences without allowing role or status modification."""
    payload = request.get_json(silent=True)
    updated = update_current_user_profile(g.current_user, payload)
    return success_response(updated)
