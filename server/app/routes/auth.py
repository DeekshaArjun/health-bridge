"""Public citizen registration endpoint backed by Supabase Auth Admin API."""

from flask import Blueprint, request

from app.services.user_service import register_citizen_account
from app.utils.responses import success_response

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/auth/register")
def register_citizen():
    """Register a confirmed citizen account and store initial settings in PostgreSQL."""
    payload = request.get_json(silent=True)
    profile = register_citizen_account(payload)
    return success_response(profile, status_code=201)
