"""Public read-only endpoints for categories, schemes, and local providers."""

from flask import Blueprint, request

from app.services.catalogue_service import (
    get_public_provider,
    get_public_scheme,
    list_categories_metadata,
    list_public_providers,
    list_public_schemes,
)
from app.utils.responses import success_response

public_bp = Blueprint("public", __name__)


@public_bp.get("/categories")
def get_categories():
    """Return active MVP categories, planned extensions, and supported Mysuru localities."""
    return success_response(list_categories_metadata())


@public_bp.get("/schemes")
def get_schemes():
    """List active government schemes with explicit verification and demo metadata."""
    items, next_cursor = list_public_schemes(request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@public_bp.get("/schemes/<string:scheme_id>")
def get_scheme_detail(scheme_id: str):
    """Retrieve a single active scheme with source provenance."""
    return success_response(get_public_scheme(scheme_id))


@public_bp.get("/providers")
def get_providers():
    """List active providers; verified-only by default unless includeDemo=true."""
    items, next_cursor = list_public_providers(request.args)
    return success_response(items, meta={"nextCursor": next_cursor})


@public_bp.get("/providers/<string:provider_id>")
def get_provider_detail(provider_id: str):
    """Retrieve a single public provider record."""
    return success_response(get_public_provider(provider_id))
