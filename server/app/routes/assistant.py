"""Bounded AI explanation endpoint."""

from flask import Blueprint, request

from app.auth.decorators import require_auth
from app.services.assistant_service import explain_approved_context
from app.utils.responses import success_response

assistant_bp = Blueprint("assistant", __name__)


@assistant_bp.post("/assistant/explain")
@require_auth
def explain_context():
    """Explain approved scheme/provider records in English or Kannada with deterministic fallback."""
    payload = request.get_json(silent=True)
    result = explain_approved_context(payload)
    return success_response(result)
