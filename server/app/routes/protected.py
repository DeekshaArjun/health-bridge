"""Admin-only operational routes for catalogue management, oversight, and audit logs."""

from flask import Blueprint, g, request

from app.auth.decorators import require_roles
from app.services.admin_service import (
    create_admin_provider,
    create_admin_scheme,
    get_admin_dashboard_overview,
    list_admin_audit_logs,
    list_admin_providers,
    list_admin_referrals,
    list_admin_schemes,
    update_admin_provider,
    update_admin_scheme,
)
from app.utils.responses import success_response

protected_bp = Blueprint("protected", __name__)


@protected_bp.get("/admin/overview")
@require_roles("admin")
def admin_overview():
    """Admin-only operational summary counts."""
    return success_response(get_admin_dashboard_overview())


@protected_bp.get("/admin/schemes")
@require_roles("admin")
def admin_list_schemes():
    items, next_cursor = list_admin_schemes(request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@protected_bp.post("/admin/schemes")
@require_roles("admin")
def admin_create_scheme():
    payload = request.get_json(silent=True) or {}
    created = create_admin_scheme(g.current_user, payload)
    return success_response(created, status_code=201)


@protected_bp.patch("/admin/schemes/<string:scheme_id>")
@require_roles("admin")
def admin_update_scheme(scheme_id: str):
    payload = request.get_json(silent=True) or {}
    updated = update_admin_scheme(g.current_user, scheme_id, payload)
    return success_response(updated)


@protected_bp.get("/admin/providers")
@require_roles("admin")
def admin_list_providers():
    items, next_cursor = list_admin_providers(request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@protected_bp.post("/admin/providers")
@require_roles("admin")
def admin_create_provider():
    payload = request.get_json(silent=True) or {}
    created = create_admin_provider(g.current_user, payload)
    return success_response(created, status_code=201)


@protected_bp.patch("/admin/providers/<string:provider_id>")
@require_roles("admin")
def admin_update_provider(provider_id: str):
    payload = request.get_json(silent=True) or {}
    updated = update_admin_provider(g.current_user, provider_id, payload)
    return success_response(updated)


@protected_bp.get("/admin/referrals")
@require_roles("admin")
def admin_list_referrals():
    items, next_cursor = list_admin_referrals(request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@protected_bp.get("/admin/audit-logs")
@require_roles("admin")
def admin_list_audit_logs():
    items, next_cursor = list_admin_audit_logs(request.args)
    return success_response(items, meta={"nextCursor": next_cursor})
