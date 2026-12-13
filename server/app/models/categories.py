"""Extensible assistance category registry and Mysuru locality constants."""

DEFAULT_DISTRICT = "Mysuru"

MYSURU_LOCALITIES = (
    "Saraswathipuram",
    "Vijayanagar",
    "Kuvempunagar",
    "Jayanagar",
    "Nazarbad",
    "Gokulam",
    "Hebbal",
    "Chamundipuram",
    "Other (Mysuru District)",
)

# Public approximate locality center coordinates (non-personal, demo-level guidance)
LOCALITY_COORDINATES = {
    "Saraswathipuram": {"latitude": 12.2995, "longitude": 76.6345},
    "Vijayanagar": {"latitude": 12.3335, "longitude": 76.6186},
    "Kuvempunagar": {"latitude": 12.2882, "longitude": 76.6258},
    "Jayanagar": {"latitude": 12.2869, "longitude": 76.6495},
    "Nazarbad": {"latitude": 12.3078, "longitude": 76.6637},
    "Gokulam": {"latitude": 12.3274, "longitude": 76.6285},
    "Hebbal": {"latitude": 12.3563, "longitude": 76.6054},
    "Chamundipuram": {"latitude": 12.2932, "longitude": 76.6471},
}

# Category registry: only food and medicine are active for MVP.
# Additional government assistance categories can be enabled via configuration later.
CATEGORY_REGISTRY = {
    "food": {
        "id": "food",
        "enabledForMvp": True,
        "labels": {"en": "Food Assistance", "kn": "ಆಹಾರ ಸಹಾಯ"},
        "description": {
            "en": "Ration schemes, cooked meal centres, and dry-ration support.",
            "kn": "ಪಡಿತರ ಯೋಜನೆಗಳು, ಸಿದ್ಧ ಆಹಾರ ಕೇಂದ್ರಗಳು ಮತ್ತು ಒಣ ಆಹಾರ ಧಾನ್ಯ ಸಹಾಯ.",
        },
    },
    "medicine": {
        "id": "medicine",
        "enabledForMvp": True,
        "labels": {"en": "Medicine & Healthcare Assistance", "kn": "ಔಷಧಿ ಮತ್ತು ಆರೋಗ್ಯ ಸಹಾಯ"},
        "description": {
            "en": "Health assurance schemes, generic medicine centres, and medical aid.",
            "kn": "ಆರೋಗ್ಯ ಭದ್ರತಾ ಯೋಜನೆಗಳು, ಜೆನೆರಿಕ್ ಔಷಧಿ ಕೇಂದ್ರಗಳು ಮತ್ತು ವೈದ್ಯಕೀಯ ಸಹಾಯ.",
        },
    },
    "education": {
        "id": "education",
        "enabledForMvp": False,
        "labels": {"en": "Education & Scholarships", "kn": "ಶಿಕ್ಷಣ ಮತ್ತು ವಿದ್ಯಾರ್ಥಿವೇತನ"},
        "description": {
            "en": "Planned post-MVP category for student scholarships and learning aid.",
            "kn": "ವಿದ್ಯಾರ್ಥಿವೇತನ ಮತ್ತು ಕಲಿಕಾ ಸಹಾಯಕ್ಕಾಗಿ ಮುಂದಿನ ಹಂತದ ವಿಭಾಗ.",
        },
    },
    "housing": {
        "id": "housing",
        "enabledForMvp": False,
        "labels": {"en": "Housing Support", "kn": "ವಸತಿ ಸಹಾಯ"},
        "description": {
            "en": "Planned post-MVP category for housing welfare schemes.",
            "kn": "ವಸತಿ ಕಲ್ಯಾಣ ಯೋಜನೆಗಳಿಗಾಗಿ ಮುಂದಿನ ಹಂತದ ವಿಭಾಗ.",
        },
    },
    "pensions": {
        "id": "pensions",
        "enabledForMvp": False,
        "labels": {"en": "Social Security & Pensions", "kn": "ಸಾಮಾಜಿಕ ಭದ್ರತೆ ಮತ್ತು ಪಿಂಚಣಿ"},
        "description": {
            "en": "Planned post-MVP category for elderly and social security pensions.",
            "kn": "ಹಿರಿಯ ನಾಗರಿಕ ಮತ್ತು ಸಾಮಾಜಿಕ ಭದ್ರತಾ ಪಿಂಚಣಿಗಳಿಗಾಗಿ ಮುಂದಿನ ಹಂತದ ವಿಭಾಗ.",
        },
    },
}


def get_mvp_categories() -> list[dict]:
    """Return all categories enabled for the current MVP."""
    return [item for item in CATEGORY_REGISTRY.values() if item["enabledForMvp"]]


def get_all_categories() -> list[dict]:
    """Return all registered categories, including planned post-MVP categories."""
    return list(CATEGORY_REGISTRY.values())


def is_mvp_category(category: str) -> bool:
    """Check whether a category ID is active for the MVP."""
    entry = CATEGORY_REGISTRY.get(category)
    return bool(entry and entry["enabledForMvp"])


def is_known_category(category: str) -> bool:
    """Check whether a category ID exists in the extensible registry."""
    return category in CATEGORY_REGISTRY
