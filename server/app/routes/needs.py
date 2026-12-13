"""Needs assessment and deterministic scheme matching endpoints (Phases 5-6)."""

from flask import Blueprint, g, request

from app.auth.decorators import require_roles
from app.services.matching_service import match_schemes_for_user
from app.services.referral_service import create_need_assessment, get_need_detail
from app.services.user_service import list_scoped_needs
from app.utils.responses import success_response

needs_bp = Blueprint("needs", __name__)


@needs_bp.post("/needs")
@require_roles("citizen", "health_worker")
def create_need():
    """Create a validated food or medicine needs assessment."""
    payload = request.get_json(silent=True)
    need = create_need_assessment(g.current_user, payload)
    return success_response(need, status_code=201)


@needs_bp.get("/needs")
@require_roles("citizen", "health_worker", "admin")
def get_needs():
    """List needs records strictly scoped to the caller's role and ownership."""
    items, next_cursor = list_scoped_needs(g.current_user, request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@needs_bp.get("/needs/<string:need_id>")
@require_roles("citizen", "health_worker", "admin")
def get_need(need_id: str):
    """Retrieve a single permitted need assessment."""
    return success_response(get_need_detail(g.current_user, need_id))


@needs_bp.post("/schemes/match")
@require_roles("citizen", "health_worker", "admin")
def match_schemes():
    """Evaluate screening answers against deterministic scheme eligibility rules."""
    payload = request.get_json(silent=True)
    result = match_schemes_for_user(g.current_user, payload)
    return success_response(result)
