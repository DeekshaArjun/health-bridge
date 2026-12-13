"""Public catalogue services for categories, schemes, and local providers."""

import math

from app.models.categories import (
    DEFAULT_DISTRICT,
    LOCALITY_COORDINATES,
    MYSURU_LOCALITIES,
    get_all_categories,
    is_known_category,
)
from app.models.constants import PROVIDER_SERVICE_TYPES, SCHEME_TYPES
from app.repositories.providers_repo import ProvidersRepository
from app.repositories.schemes_repo import SchemesRepository
from app.utils.errors import NotFoundError, ValidationError
from app.validation.validators import validate_coordinates, validate_pagination_params

AVAILABILITY_RANK = {"available": 0, "unknown": 1, "unavailable": 2}
_COMMUNITY_KEYWORDS = (
    "ngo",
    "committee",
    "organisation",
    "organization",
    "samsthe",
    "ashrama",
    "red cross",
    "svym",
    "akshaya",
    "odanadi",
    "dlsa",
    "legal services",
    "charitable",
    "seva",
    "volunteer",
    "relief",
    "trust",
)


def _collect_text_blobs(*values) -> str:
    parts = []
    for val in values:
        if isinstance(val, dict):
            parts.extend(str(v) for v in val.values() if v)
        elif val:
            parts.append(str(val))
    return " ".join(parts).lower()


def infer_provider_service_type(provider: dict) -> str:
    """Classify provider as food_center, medicine_service, or community_org."""
    contact = provider.get("contactMethod")
    if isinstance(contact, dict) and contact.get("serviceType") in PROVIDER_SERVICE_TYPES:
        return contact["serviceType"]

    text = _collect_text_blobs(
        provider.get("slug"),
        provider.get("name"),
        provider.get("description"),
        provider.get("verificationSource"),
    )
    if any(kw in text for kw in _COMMUNITY_KEYWORDS):
        return "community_org"
    categories = provider.get("categories") or []
    if "medicine" in categories:
        return "medicine_service"
    return "food_center"


def infer_scheme_type(scheme: dict) -> str:
    """Classify scheme as government_welfare or community_support."""
    text = _collect_text_blobs(
        scheme.get("slug"),
        scheme.get("name"),
        scheme.get("department"),
        scheme.get("sourceTitle"),
    )
    if any(kw in text for kw in ("ngo", "red cross", "svym", "akshaya", "odanadi", "committee")):
        return "community_support"
    return "government_welfare"


def parse_bool_param(raw_value: str | None, default: bool = False) -> bool:
    if raw_value is None or raw_value == "":
        return default
    lowered = raw_value.strip().lower()
    if lowered in ("true", "1", "yes"):
        return True
    if lowered in ("false", "0", "no"):
        return False
    raise ValidationError("Boolean query parameter must be 'true' or 'false'.")


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute approximate great-circle distance in kilometers."""
    radius_km = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * radius_km * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _resolve_reference_coords(query_params, locality: str | None) -> tuple[float | None, float | None]:
    raw_lat = query_params.get("latitude")
    raw_lng = query_params.get("longitude")
    if raw_lat is not None or raw_lng is not None:
        return validate_coordinates(raw_lat, raw_lng)
    if locality and locality in LOCALITY_COORDINATES:
        coords = LOCALITY_COORDINATES[locality]
        return coords["latitude"], coords["longitude"]
    return None, None


def list_categories_metadata() -> dict:
    """Return active MVP categories, planned future categories, and Mysuru localities."""
    return {
        "categories": get_all_categories(),
        "serviceTypes": list(PROVIDER_SERVICE_TYPES),
        "schemeTypes": list(SCHEME_TYPES),
        "defaultDistrict": DEFAULT_DISTRICT,
        "localities": list(MYSURU_LOCALITIES),
        "localityCoordinates": LOCALITY_COORDINATES,
    }


def list_public_schemes(query_params) -> tuple[list[dict], str | None]:
    category = query_params.get("category") or None
    if category and not is_known_category(category):
        raise ValidationError("Unknown assistance category.")

    scheme_type = query_params.get("schemeType") or None
    if scheme_type and scheme_type not in SCHEME_TYPES:
        raise ValidationError("Unknown schemeType filter.")

    district = query_params.get("district") or None
    include_demo = parse_bool_param(query_params.get("includeDemo"), default=False)
    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None

    extra_predicate = (lambda item: infer_scheme_type(item) == scheme_type) if scheme_type else None
    items, next_cursor = SchemesRepository().list_public_schemes(
        category=category,
        district=district,
        include_demo=include_demo,
        limit=limit,
        cursor=cursor,
        extra_predicate=extra_predicate,
    )
    enriched = []
    for item in items:
        scheme = dict(item)
        scheme["schemeType"] = infer_scheme_type(scheme)
        enriched.append(scheme)
    return enriched, next_cursor


def get_public_scheme(scheme_id: str) -> dict:
    scheme = SchemesRepository().get_or_404(scheme_id, "Scheme not found.")
    if not scheme.get("active") or scheme.get("verificationStatus") == "inactive":
        raise NotFoundError("Scheme not found.")
    result = dict(scheme)
    result["schemeType"] = infer_scheme_type(result)
    return result


def list_public_providers(query_params) -> tuple[list[dict], str | None]:
    category = query_params.get("category") or None
    if category and not is_known_category(category):
        raise ValidationError("Unknown assistance category.")

    service_type = query_params.get("serviceType") or None
    if service_type and service_type not in PROVIDER_SERVICE_TYPES:
        raise ValidationError("Unknown serviceType filter.")

    district = query_params.get("district") or None
    locality = query_params.get("locality") or None
    if locality and locality not in MYSURU_LOCALITIES:
        raise ValidationError("Unknown Mysuru locality.")

    ref_locality = query_params.get("refLocality") or None
    if ref_locality and ref_locality not in MYSURU_LOCALITIES:
        raise ValidationError("Unknown Mysuru reference locality.")

    search_text = (query_params.get("q") or "").strip() or None
    include_demo = parse_bool_param(query_params.get("includeDemo"), default=False)
    limit = validate_pagination_params(query_params.get("limit"))
    cursor = query_params.get("cursor") or None
    ref_lat, ref_lng = _resolve_reference_coords(query_params, locality or ref_locality)

    extra_predicate = (
        (lambda item: infer_provider_service_type(item) == service_type) if service_type else None
    )
    items, next_cursor = ProvidersRepository().list_public_providers(
        category=category,
        district=district,
        locality=locality,
        search_text=search_text,
        include_demo=include_demo,
        limit=limit,
        cursor=cursor,
        extra_predicate=extra_predicate,
    )

    enriched = []
    for item in items:
        provider = dict(item)
        provider["serviceType"] = infer_provider_service_type(provider)
        p_lat = provider.get("latitude")
        p_lng = provider.get("longitude")
        if (
            ref_lat is not None
            and ref_lng is not None
            and isinstance(p_lat, (int, float))
            and isinstance(p_lng, (int, float))
        ):
            provider["distanceKm"] = round(_haversine_km(ref_lat, ref_lng, p_lat, p_lng), 1)
            provider["distanceIsApproximate"] = True
        else:
            provider["distanceKm"] = None
            provider["distanceIsApproximate"] = False
        enriched.append(provider)

    enriched.sort(
        key=lambda p: (
            AVAILABILITY_RANK.get(p.get("availabilityStatus"), 9),
            p["distanceKm"] if p["distanceKm"] is not None else 9999.0,
        )
    )
    return enriched, next_cursor


def get_public_provider(provider_id: str) -> dict:
    provider = ProvidersRepository().get_or_404(provider_id, "Provider not found.")
    if not provider.get("active") or provider.get("verificationStatus") == "rejected":
        raise NotFoundError("Provider not found.")
    result = dict(provider)
    result["serviceType"] = infer_provider_service_type(result)
    return result
