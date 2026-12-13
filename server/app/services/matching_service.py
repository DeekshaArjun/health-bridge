"""Deterministic rule-based scheme matching engine (Phase 6)."""

from app.models.categories import DEFAULT_DISTRICT, is_mvp_category
from app.repositories.needs_repo import NeedsRepository
from app.repositories.schemes_repo import SchemesRepository
from app.utils.errors import NotFoundError, ValidationError
from app.validation.validators import validate_need_payload


def _evaluate_rule(rule: dict, answers: dict) -> str:
    """Return 'matched', 'unmet', or 'unknown' for a single deterministic rule."""
    field = rule.get("field")
    op = rule.get("op")
    expected = rule.get("value")

    if not field or not op:
        return "unknown"

    actual = answers.get(field)
    if actual is None or actual == "" or actual == "unsure":
        return "unknown"

    if op == "in":
        return "matched" if isinstance(expected, list) and actual in expected else "unmet"
    if op == "eq":
        return "matched" if actual == expected else "unmet"
    if op == "neq":
        return "matched" if actual != expected else "unmet"
    return "unknown"


def _rule_label(rule: dict) -> dict:
    label = rule.get("label")
    if isinstance(label, dict):
        return label
    text = str(label or rule.get("field") or "Eligibility criterion")
    return {"en": text, "kn": text}


def evaluate_scheme_for_answers(scheme: dict, answers: dict) -> dict:
    """Deterministically evaluate a single scheme against non-sensitive answers."""
    rules = scheme.get("eligibilityRules") or []
    matched_criteria = []
    unmet_criteria = []
    unknown_criteria = []
    has_unrecognized_rule = False

    for rule in rules:
        op = rule.get("op")
        if op not in ("in", "eq", "neq"):
            has_unrecognized_rule = True
        outcome = _evaluate_rule(rule, answers)
        entry = {
            "field": rule.get("field"),
            "label": _rule_label(rule),
        }
        if outcome == "matched":
            matched_criteria.append(entry)
        elif outcome == "unmet":
            unmet_criteria.append(entry)
        else:
            unknown_criteria.append(entry)

    if unmet_criteria:
        match_status = "CRITERIA_NOT_MET"
    elif unknown_criteria:
        match_status = "INSUFFICIENT_INFORMATION"
    elif not rules or has_unrecognized_rule:
        match_status = "NEEDS_REVIEW"
    else:
        match_status = "POTENTIAL_MATCH"

    return {
        "schemeId": scheme["id"],
        "name": scheme.get("name"),
        "department": scheme.get("department"),
        "category": scheme.get("category"),
        "matchStatus": match_status,
        "matchedCriteria": matched_criteria,
        "unmetCriteria": unmet_criteria,
        "unknownCriteria": unknown_criteria,
        "sourceUrl": scheme.get("officialUrl"),
        "sourceTitle": scheme.get("sourceTitle"),
        "lastVerifiedAt": scheme.get("lastVerifiedAt"),
        "verificationStatus": scheme.get("verificationStatus"),
        "isDemo": bool(scheme.get("isDemo", False)),
        "disclaimer": (
            "Potentially matches published criteria only. "
            "Final eligibility and approval are decided by the official authority."
        ),
    }


def match_schemes_for_user(current_user: dict, payload: dict) -> dict:
    """Evaluate schemes from either a saved needId or an inline screening payload."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    include_demo = bool(payload.get("includeDemo", False))
    need_id = payload.get("needId")

    if need_id:
        need = NeedsRepository().get_or_404(need_id, "Need assessment not found.")
        role = current_user.get("role")
        uid = current_user.get("id")
        is_owner = need.get("userId") == uid
        is_assigned_worker = role == "health_worker" and uid in (need.get("assignedWorkerIds") or [])
        if not (is_owner or is_assigned_worker or role == "admin"):
            raise NotFoundError("Need assessment not found.")

        category = need["category"]
        district = need.get("district", DEFAULT_DISTRICT)
        answers = need.get("answers") or {}
    else:
        validated = validate_need_payload(
            {
                "category": payload.get("category"),
                "district": payload.get("district", DEFAULT_DISTRICT),
                "locality": payload.get("locality"),
                "answers": payload.get("answers", {}),
            }
        )
        category = validated["category"]
        district = validated["district"]
        answers = validated["answers"]

    if not is_mvp_category(category):
        raise ValidationError("Unsupported category for scheme matching.")

    schemes, _ = SchemesRepository().list_public_schemes(
        category=category,
        district=district,
        include_demo=include_demo,
        limit=50,
    )

    results = [evaluate_scheme_for_answers(scheme, answers) for scheme in schemes]
    # Rank POTENTIAL_MATCH first, then NEEDS_REVIEW / INSUFFICIENT_INFORMATION, then CRITERIA_NOT_MET
    order = {
        "POTENTIAL_MATCH": 0,
        "NEEDS_REVIEW": 1,
        "INSUFFICIENT_INFORMATION": 2,
        "CRITERIA_NOT_MET": 3,
    }
    results.sort(key=lambda item: (order.get(item["matchStatus"], 9), bool(item["isDemo"])))

    return {
        "category": category,
        "district": district,
        "needId": need_id,
        "results": results,
    }
