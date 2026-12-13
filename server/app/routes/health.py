"""Health check endpoint."""

from datetime import datetime, timezone
from flask import Blueprint, current_app

from app.utils.responses import success_response

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health_check():
    """Return deployment health status without exposing private or secret data."""
    payload = {
        "status": "ok",
        "service": "healthbridge-ai-api",
        "environment": current_app.config.get("APP_ENV", "development"),
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    return success_response(payload)
