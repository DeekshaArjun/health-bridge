"""Server-side validation and serialization helpers for PostgreSQL records."""

from datetime import datetime, timezone
from urllib.parse import urlparse

from app.models.categories import DEFAULT_DISTRICT, MYSURU_LOCALITIES, is_known_category, is_mvp_category
from app.models.constants import (
    CONFIRMATION_TYPES,
    CONSENT_STATUSES,
    FOOD_SUPPORT_TYPES,
    HOUSEHOLD_SIZES,
    LANGUAGES,
    MEDICINE_SUPPORT_TYPES,
    PROVIDER_AVAILABILITY_STATUSES,
    PROVIDER_VERIFICATION_STATUSES,
    REFERRAL_STATUSES,
    REFERRAL_TRANSITIONS,
    ROLES,
    SCHEME_COVERAGES,
    SCHEME_VERIFICATION_STATUSES,
    SCREENING_AGE_GROUPS,
    SCREENING_RATION_TYPES,
    SCREENING_URGENCY,
    SCREENING_YES_NO_UNSURE,
    USER_STATUSES,
)
from app.utils.errors import ConflictError, ValidationError


def to_iso_timestamp(value):
    """Convert datetime or timestamp values to UTC ISO-8601 strings."""
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if hasattr(value, "tzinfo"):
        dt = value
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
        return dt.isoformat().replace("+00:00", "Z")
    return str(value)


def serialize_document(doc: dict | None) -> dict | None:
    """Recursively convert datetime values inside a document dict to ISO-8601 strings."""
    if doc is None:
        return None
    result = {}
    for key, value in doc.items():
        if hasattr(value, "tzinfo") and not isinstance(value, str):
            result[key] = to_iso_timestamp(value)
        elif isinstance(value, dict):
            result[key] = serialize_document(value)
        elif isinstance(value, list):
            result[key] = [
                serialize_document(item)
                if isinstance(item, dict)
                else (to_iso_timestamp(item) if hasattr(item, "tzinfo") and not isinstance(item, str) else item)
                for item in value
            ]
        else:
            result[key] = value
    return result


def reject_unexpected_fields(payload: dict, allowed_fields: set[str]) -> None:
    """Reject unknown or forbidden fields in request payloads."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")
    unexpected = sorted(set(payload.keys()) - allowed_fields)
    if unexpected:
        raise ValidationError(
            "Request contains unsupported or restricted fields.",
            details=[{"field": field, "reason": "Field is not permitted."} for field in unexpected],
        )


def validate_http_url(url: str, field_name: str = "officialUrl") -> str:
    """Validate an HTTP/HTTPS URL string."""
    if not isinstance(url, str) or not url.strip():
        raise ValidationError(f"{field_name} is required.")
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValidationError(f"{field_name} must be a valid http or https URL.")
    return url.strip()


def validate_coordinates(latitude, longitude) -> tuple[float | None, float | None]:
    """Validate optional coordinate pair."""
    if latitude is None and longitude is None:
        return None, None
    if latitude is None or longitude is None:
        raise ValidationError("Both latitude and longitude are required when coordinates are provided.")
    try:
        lat = float(latitude)
        lng = float(longitude)
    except (TypeError, ValueError) as exc:
        raise ValidationError("Latitude and longitude must be valid numbers.") from exc
    if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lng <= 180.0):
        raise ValidationError("Coordinates are out of valid geographic bounds.")
    return lat, lng


def validate_user_profile_patch(payload: dict) -> dict:
    """Validate citizen/user profile self-update fields; blocks role/status escalation."""
    allowed = {"displayName", "preferredLanguage", "locality", "phone"}
    reject_unexpected_fields(payload, allowed)

    if not payload:
        raise ValidationError("At least one updatable profile field is required.")

    updates = {}
    if "displayName" in payload:
        name = payload["displayName"]
        if not isinstance(name, str) or not (1 <= len(name.strip()) <= 80):
            raise ValidationError("displayName must be between 1 and 80 characters.")
        updates["displayName"] = name.strip()

    if "preferredLanguage" in payload:
        lang = payload["preferredLanguage"]
        if lang not in LANGUAGES:
            raise ValidationError("preferredLanguage must be 'en' or 'kn'.")
        updates["preferredLanguage"] = lang

    if "locality" in payload:
        locality = payload["locality"]
        if locality is not None and locality != "":
            if locality not in MYSURU_LOCALITIES:
                raise ValidationError("Selected locality is not in the supported Mysuru list.")
            updates["locality"] = locality
        else:
            updates["locality"] = None

    if "phone" in payload:
        phone = payload["phone"]
        if phone is not None and phone != "":
            if not isinstance(phone, str) or len(phone.strip()) > 20:
                raise ValidationError("phone must be a valid short contact string.")
            updates["phone"] = phone.strip()
        else:
            updates["phone"] = None

    return updates


def validate_user_record(data: dict) -> dict:
    """Validate full user record fields before persisting."""
    role = data.get("role", "citizen")
    if role not in ROLES:
        raise ValidationError("Invalid user role.")
    status = data.get("status", "active")
    if status not in USER_STATUSES:
        raise ValidationError("Invalid user status.")
    lang = data.get("preferredLanguage", "en")
    if lang not in LANGUAGES:
        raise ValidationError("Invalid preferredLanguage.")
    if role == "provider" and not data.get("providerId"):
        raise ValidationError("providerId is required when role is 'provider'.")
    return data


def validate_need_payload(payload: dict, allow_citizen_id: bool = False) -> dict:
    """Validate approved non-sensitive Phase 0 screening payload."""
    allowed = {"category", "district", "locality", "answers"}
    if allow_citizen_id:
        allowed.add("citizenId")
    reject_unexpected_fields(payload, allowed)

    category = payload.get("category")
    if not is_mvp_category(category):
        raise ValidationError("Category must be one of the active MVP categories ('food' or 'medicine').")

    district = payload.get("district", DEFAULT_DISTRICT)
    if district != DEFAULT_DISTRICT:
        raise ValidationError("Only 'Mysuru' district is supported in the current MVP.")

    locality = payload.get("locality")
    if locality is not None and locality != "" and locality not in MYSURU_LOCALITIES:
        raise ValidationError("Invalid Mysuru locality.")

    answers = payload.get("answers")
    if not isinstance(answers, dict):
        raise ValidationError("answers must be an object.")

    common_allowed = {"ageGroup", "rationCardType", "hasStateHealthCard", "urgency"}
    category_allowed = (
        {"foodSupportType", "householdSize"}
        if category == "food"
        else {"medicineSupportType", "hasDoctorPrescription"}
    )
    reject_unexpected_fields(answers, common_allowed | category_allowed)

    if "ageGroup" in answers and answers["ageGroup"] not in SCREENING_AGE_GROUPS:
        raise ValidationError("Invalid ageGroup value.")
    if "rationCardType" in answers and answers["rationCardType"] not in SCREENING_RATION_TYPES:
        raise ValidationError("Invalid rationCardType value.")
    if "hasStateHealthCard" in answers and answers["hasStateHealthCard"] not in SCREENING_YES_NO_UNSURE:
        raise ValidationError("Invalid hasStateHealthCard value.")
    if "urgency" in answers and answers["urgency"] not in SCREENING_URGENCY:
        raise ValidationError("Invalid urgency value.")

    if category == "food":
        if "foodSupportType" in answers and answers["foodSupportType"] not in FOOD_SUPPORT_TYPES:
            raise ValidationError("Invalid foodSupportType value.")
        if "householdSize" in answers and answers["householdSize"] not in HOUSEHOLD_SIZES:
            raise ValidationError("Invalid householdSize value.")
    elif category == "medicine":
        if "medicineSupportType" in answers and answers["medicineSupportType"] not in MEDICINE_SUPPORT_TYPES:
            raise ValidationError("Invalid medicineSupportType value.")
        if "hasDoctorPrescription" in answers and answers["hasDoctorPrescription"] not in SCREENING_YES_NO_UNSURE:
            raise ValidationError("Invalid hasDoctorPrescription value.")

    return {
        "category": category,
        "district": district,
        "locality": locality or None,
        "answers": answers,
    }


def validate_scheme_record(data: dict) -> dict:
    """Validate a scheme document against DATABASE.md."""
    if not data.get("name") or not data.get("department") or not data.get("description"):
        raise ValidationError("Scheme name, department, and description are required.")
    if not is_known_category(data.get("category")):
        raise ValidationError("Unknown assistance category for scheme.")
    validate_http_url(data.get("officialUrl"), "officialUrl")
    if not data.get("sourceTitle"):
        raise ValidationError("sourceTitle is required.")
    if not data.get("authoritativeCriteriaText"):
        raise ValidationError("authoritativeCriteriaText is required.")
    if data.get("verificationStatus") not in SCHEME_VERIFICATION_STATUSES:
        raise ValidationError("Invalid scheme verificationStatus.")
    if data.get("coverage") not in SCHEME_COVERAGES:
        raise ValidationError("Invalid scheme coverage.")
    if not isinstance(data.get("isDemo"), bool):
        raise ValidationError("isDemo must be a boolean.")
    if not isinstance(data.get("active"), bool):
        raise ValidationError("active must be a boolean.")
    if not isinstance(data.get("eligibilityRules"), list):
        raise ValidationError("eligibilityRules must be a list.")
    if data.get("isDemo") and data.get("verificationStatus") == "verified":
        raise ValidationError("Demo schemes must never be marked as officially verified.")
    return data


def validate_provider_record(data: dict) -> dict:
    """Validate a provider document against DATABASE.md."""
    if not data.get("name") or not data.get("address"):
        raise ValidationError("Provider name and address are required.")
    categories = data.get("categories")
    if not isinstance(categories, list) or not categories or not all(is_known_category(c) for c in categories):
        raise ValidationError("Provider categories must be a non-empty list of valid categories.")
    if data.get("district") != DEFAULT_DISTRICT:
        raise ValidationError("Provider district must be 'Mysuru' for MVP.")
    if data.get("availabilityStatus") not in PROVIDER_AVAILABILITY_STATUSES:
        raise ValidationError("Invalid availabilityStatus.")
    if data.get("verificationStatus") not in PROVIDER_VERIFICATION_STATUSES:
        raise ValidationError("Invalid provider verificationStatus.")
    if not isinstance(data.get("isDemo"), bool) or not isinstance(data.get("active"), bool):
        raise ValidationError("isDemo and active must be booleans.")
    if data.get("isDemo") and data.get("verificationStatus") == "verified":
        raise ValidationError("Demo providers must never be marked as verified real providers.")
    validate_coordinates(data.get("latitude"), data.get("longitude"))
    return data


def validate_consent_record(data: dict) -> dict:
    """Validate a consent record against DATABASE.md."""
    for field in ("userId", "needId", "providerId", "purpose", "recordedBy"):
        if not data.get(field):
            raise ValidationError(f"{field} is required.")
    shared = data.get("sharedFields")
    if not isinstance(shared, list) or not shared:
        raise ValidationError("sharedFields must be a non-empty list.")
    if data.get("status", "granted") not in CONSENT_STATUSES:
        raise ValidationError("Invalid consent status.")
    return data


def validate_referral_transition(current_status: str, next_status: str) -> None:
    """Enforce allowed referral state transitions per DATABASE.md."""
    if current_status not in REFERRAL_STATUSES or next_status not in REFERRAL_STATUSES:
        raise ValidationError("Unknown referral status.")
    allowed = REFERRAL_TRANSITIONS.get(current_status, ())
    if next_status not in allowed:
        raise ConflictError(
            f"Cannot transition referral from '{current_status}' to '{next_status}'."
        )


def validate_confirmation_type(confirmation_type: str) -> str:
    """Validate dual-confirmation type enum."""
    if confirmation_type not in CONFIRMATION_TYPES:
        raise ValidationError("Invalid confirmationType.")
    return confirmation_type


def validate_pagination_params(raw_limit: str | None, default_limit: int = 20, max_limit: int = 50) -> int:
    """Parse and clamp pagination page size."""
    if raw_limit is None or raw_limit == "":
        return default_limit
    try:
        limit = int(raw_limit)
    except ValueError as exc:
        raise ValidationError("limit must be an integer.") from exc
    if limit < 1 or limit > max_limit:
        raise ValidationError(f"limit must be between 1 and {max_limit}.")
    return limit
