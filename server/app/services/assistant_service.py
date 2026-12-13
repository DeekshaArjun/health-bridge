"""Bounded AI explanation service with deterministic bilingual fallback (Phase 8).

Strict rules:
- Explains ONLY retrieved, approved/catalogue scheme or provider records.
- Never determines eligibility or changes referral state.
- Never provides medical diagnosis or prescriptions.
- Never invents schemes, benefits, deadlines, documents, or URLs.
- Never sends PII or raw screening answers to an external LLM.
- Works seamlessly without an LLM API key via deterministic fallback templates.
"""

import os
import httpx
from flask import current_app

from app.models.constants import LANGUAGES
from app.repositories.providers_repo import ProvidersRepository
from app.repositories.schemes_repo import SchemesRepository
from app.utils.errors import ValidationError
from app.validation.validators import reject_unexpected_fields


def _pick_lang(value, language: str) -> str:
    if not value:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return str(value.get(language) or value.get("en") or value.get("kn") or "")
    return str(value)


def _format_list(items, language: str) -> list[str]:
    if not isinstance(items, list):
        return []
    return [text for text in (_pick_lang(entry, language) for entry in items) if text]


def _build_deterministic_scheme_explanation(scheme: dict, language: str) -> str:
    name = _pick_lang(scheme.get("name"), language)
    dept = _pick_lang(scheme.get("department"), language)
    desc = _pick_lang(scheme.get("description"), language)
    criteria = scheme.get("authoritativeCriteriaText") or ""
    benefits = _format_list(scheme.get("benefits"), language)
    docs = _format_list(scheme.get("requiredDocuments"), language)
    steps = _format_list(scheme.get("applicationSteps"), language)
    is_verified = scheme.get("verificationStatus") == "verified" and not scheme.get("isDemo")

    if language == "kn":
        lines = [
            f"ಯೋಜನೆ: {name} ({dept})",
            desc,
            f"ಅಧಿಕೃತ ಸ್ಥಿತಿ: {'ಅಧಿಕೃತ ಮೂಲದಿಂದ ದೃಢೀಕರಿಸಲಾಗಿದೆ' if is_verified else 'ಡೆಮೊ / ಅಧಿಕೃತ ಪರಿಶೀಲನೆ ಅಗತ್ಯ'}",
        ]
        if criteria:
            lines.append(f"ಅರ್ಹತಾ ವಿವರ: {criteria}")
        if benefits:
            lines.append("ಪ್ರಮುಖ ಸೌಲಭ್ಯಗಳು: " + "; ".join(benefits))
        if docs:
            lines.append("ಅಗತ್ಯ ದಾಖಲೆಗಳು: " + "; ".join(docs))
        if steps:
            lines.append("ಮುಂದಿನ ಹಂತಗಳು: " + "; ".join(steps))
        lines.append(
            "ಗಮನಿಸಿ: ಇದು ಕೇವಲ ಮಾಹಿತಿಗಾಗಿ. ಅಂತಿಮ ಅರ್ಹತೆ ಮತ್ತು ಅನುಮೋದನೆಯನ್ನು ಸಂಬಂಧಿತ ಸರ್ಕಾರಿ ಪ್ರಾಧಿಕಾರ ಮಾತ್ರ ನಿರ್ಧರಿಸುತ್ತದೆ."
        )
        return "\n".join(lines)

    lines = [
        f"Scheme: {name} ({dept})",
        desc,
        f"Verification status: {'Official Source Verified' if is_verified else 'Demo / Needs Official Verification'}",
    ]
    if criteria:
        lines.append(f"Documented criteria: {criteria}")
    if benefits:
        lines.append("Documented benefits: " + "; ".join(benefits))
    if docs:
        lines.append("Required documents: " + "; ".join(docs))
    if steps:
        lines.append("How to apply: " + "; ".join(steps))
    lines.append(
        "Note: This explanation summarizes documented records only. Official eligibility is decided solely by the administering government authority, and this is not medical advice."
    )
    return "\n".join(lines)


def _build_deterministic_provider_explanation(provider: dict, language: str) -> str:
    name = _pick_lang(provider.get("name"), language)
    desc = _pick_lang(provider.get("description"), language)
    locality = provider.get("locality") or provider.get("district") or "Mysuru"
    availability = provider.get("availabilityStatus") or "unknown"
    is_verified = provider.get("verificationStatus") == "verified" and not provider.get("isDemo")

    if language == "kn":
        return "\n".join(
            [
                f"ಸೇವಾ ಸಂಸ್ಥೆ: {name} ({locality})",
                desc,
                f"ಸ್ಥಿತಿ: {'ದೃಢೀಕೃತ ಸಂಸ್ಥೆ' if is_verified else 'ಡೆಮೊ / ಸಿಮ್ಯುಲೇಟೆಡ್ ಸಂಸ್ಥೆ'} · ಲಭ್ಯತೆ: {availability}",
                "ಗಮನಿಸಿ: ರೆಫರಲ್ ಕಳುಹಿಸುವ ಮೊದಲು ನಿಮ್ಮ ಸ್ಪಷ್ಟ ಸಮ್ಮತಿ ಅಗತ್ಯವಿದೆ.",
            ]
        )

    return "\n".join(
        [
            f"Service provider: {name} ({locality})",
            desc,
            f"Status: {'Verified Provider' if is_verified else 'Demo / Pending Verification'} · Availability: {availability}",
            "Note: Explicit consent is always required before sharing any referral details.",
        ]
    )


def _call_optional_llm(
    language: str,
    question: str,
    sanitized_records: list[dict],
) -> str | None:
    """Call an optional OpenAI-compatible LLM endpoint using strictly non-PII record context."""
    api_key = (
        current_app.config.get("LLM_API_KEY") or os.getenv("LLM_API_KEY") or ""
    ).strip()
    if not api_key:
        return None

    model = (
        current_app.config.get("LLM_MODEL")
        or os.getenv("LLM_MODEL")
        or "gpt-4o-mini"
    ).strip()
    endpoint = (
        os.getenv("LLM_API_URL") or "https://api.openai.com/v1/chat/completions"
    ).strip()

    lang_name = "Kannada" if language == "kn" else "English"
    system_prompt = (
        f"You are HealthBridge AI's plain-language explainer for Mysuru, Karnataka. "
        f"Respond ONLY in simple {lang_name}. Explain ONLY the provided approved/demo records. "
        f"NEVER guarantee scheme eligibility or approval, NEVER provide medical diagnoses or prescriptions, "
        f"and NEVER invent schemes, benefits, deadlines, documents, or URLs."
    )

    try:
        response = httpx.post(
            endpoint,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "temperature": 0.2,
                "max_tokens": 350,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": f"Question: {question}\n\nApproved records:\n{sanitized_records}",
                    },
                ],
            },
            timeout=6.0,
        )
        response.raise_for_status()
        data = response.json()
        text = data["choices"][0]["message"]["content"].strip()
        return text or None
    except Exception:
        return None


def explain_approved_context(payload: dict) -> dict:
    """Explain retrieved schemes or providers with deterministic fallback."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    allowed = {"language", "question", "contextIds"}
    reject_unexpected_fields(payload, allowed)

    language = payload.get("language", "en")
    if language not in LANGUAGES:
        raise ValidationError("language must be 'en' or 'kn'.")

    raw_question = str(payload.get("question") or "").strip()
    if len(raw_question) > 400:
        raise ValidationError("question must be 400 characters or fewer.")
    question = raw_question or (
        "ಈ ಯೋಜನೆ ಅಥವಾ ಸೇವೆಯನ್ನು ಸರಳ ಪದಗಳಲ್ಲಿ ವಿವರಿಸಿ."
        if language == "kn"
        else "Explain this scheme or service in plain language."
    )

    context_ids = payload.get("contextIds")
    if not isinstance(context_ids, list) or not (1 <= len(context_ids) <= 5):
        raise ValidationError("contextIds must contain between 1 and 5 record IDs.")

    schemes_repo = SchemesRepository()
    providers_repo = ProvidersRepository()

    sections: list[str] = []
    sources: list[dict] = []
    sanitized_for_llm: list[dict] = []

    for cid in context_ids:
        scheme = schemes_repo.get_by_id(str(cid))
        if scheme and scheme.get("active") and scheme.get("verificationStatus") != "inactive":
            sections.append(_build_deterministic_scheme_explanation(scheme, language))
            sources.append(
                {
                    "id": scheme["id"],
                    "type": "scheme",
                    "title": _pick_lang(scheme.get("name"), language),
                    "officialUrl": scheme.get("officialUrl"),
                    "sourceTitle": scheme.get("sourceTitle"),
                    "lastVerifiedAt": scheme.get("lastVerifiedAt"),
                    "verificationStatus": scheme.get("verificationStatus"),
                    "isDemo": bool(scheme.get("isDemo", False)),
                }
            )
            sanitized_for_llm.append(
                {
                    "type": "scheme",
                    "name": _pick_lang(scheme.get("name"), language),
                    "department": _pick_lang(scheme.get("department"), language),
                    "description": _pick_lang(scheme.get("description"), language),
                    "authoritativeCriteriaText": scheme.get("authoritativeCriteriaText"),
                    "benefits": _format_list(scheme.get("benefits"), language),
                    "requiredDocuments": _format_list(scheme.get("requiredDocuments"), language),
                    "officialUrl": scheme.get("officialUrl"),
                    "isDemo": bool(scheme.get("isDemo", False)),
                    "verificationStatus": scheme.get("verificationStatus"),
                }
            )
            continue

        provider = providers_repo.get_by_id(str(cid))
        if provider and provider.get("active") and provider.get("verificationStatus") != "rejected":
            sections.append(_build_deterministic_provider_explanation(provider, language))
            sources.append(
                {
                    "id": provider["id"],
                    "type": "provider",
                    "title": _pick_lang(provider.get("name"), language),
                    "locality": provider.get("locality"),
                    "availabilityStatus": provider.get("availabilityStatus"),
                    "verificationStatus": provider.get("verificationStatus"),
                    "isDemo": bool(provider.get("isDemo", False)),
                }
            )
            sanitized_for_llm.append(
                {
                    "type": "provider",
                    "name": _pick_lang(provider.get("name"), language),
                    "description": _pick_lang(provider.get("description"), language),
                    "locality": provider.get("locality"),
                    "availabilityStatus": provider.get("availabilityStatus"),
                    "isDemo": bool(provider.get("isDemo", False)),
                    "verificationStatus": provider.get("verificationStatus"),
                }
            )

    if not sources:
        raise ValidationError("No active approved or demo records matched contextIds.")

    llm_text = _call_optional_llm(language, question, sanitized_for_llm)
    if llm_text:
        explanation = llm_text
        mode = "llm"
    else:
        explanation = "\n\n".join(sections)
        mode = "fallback"

    disclaimer = (
        "ಇದು ಮಾಹಿತಿಗಾಗಿ ಮಾತ್ರ; ಅಧಿಕೃತ ಅರ್ಹತೆ ಅಥವಾ ವೈದ್ಯಕೀಯ ಸಲಹೆಯಲ್ಲ."
        if language == "kn"
        else "Informational summary only. Does not guarantee eligibility or provide medical advice."
    )

    return {
        "language": language,
        "mode": mode,
        "explanation": explanation,
        "disclaimer": disclaimer,
        "sources": sources,
    }
