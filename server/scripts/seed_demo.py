"""Idempotent demo seed script for HealthBridge AI (Mysuru MVP).

Seeds ONLY clearly labelled demo schemes and demo providers into Supabase PostgreSQL.
Never marks demo records as officially verified. Never hardcodes passwords.

Usage:
  python scripts/seed_demo.py
"""

from datetime import datetime, timezone
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Ensure server/ is on sys.path when invoked from server/ or repository root
SERVER_DIR = Path(__file__).resolve().parent.parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from app import create_app  # noqa: E402
from app.repositories.providers_repo import ProvidersRepository  # noqa: E402
from app.repositories.schemes_repo import SchemesRepository  # noqa: E402

DEMO_VERIFIED_AT = datetime(2026, 12, 1, 0, 0, 0, tzinfo=timezone.utc)

DEMO_SCHEMES = {
    "demo-scheme-food-ration": {
        "name": {
            "en": "[Demo] Mysuru Priority Ration Support Scheme",
            "kn": "[ಡೆಮೊ] ಮೈಸೂರು ಆದ್ಯತಾ ಪಡಿತರ ಸಹಾಯ ಯೋಜನೆ",
        },
        "department": {
            "en": "Food & Civil Supplies (Demo Placeholder)",
            "kn": "ಆಹಾರ ಮತ್ತು ನಾಗರಿಕ ಸರಬರಾಜು ಇಲಾಖೆ (ಡೆಮೊ)",
        },
        "category": "food",
        "description": {
            "en": "Demo placeholder illustrating food-grain welfare support for eligible priority households in Mysuru.",
            "kn": "ಮೈಸೂರಿನ ಅರ್ಹ ಆದ್ಯತಾ ಕುಟುಂಬಗಳಿಗೆ ಆಹಾರ ಧಾನ್ಯ ಸಹಾಯವನ್ನು ತೋರಿಸುವ ಡೆಮೊ ದಾಖಲೆ.",
        },
        "authoritativeCriteriaText": "[DEMO PLACEHOLDER] Replace with verified official Karnataka Food & Civil Supplies criteria before publishing.",
        "eligibilityRules": [
            {
                "field": "rationCardType",
                "op": "in",
                "value": ["bpl_or_antyodaya"],
                "label": {"en": "Priority / BPL ration card holder", "kn": "ಬಿಪಿಎಲ್ / ಅಂತ್ಯೋದಯ ಪಡಿತರ ಚೀಟಿ"},
            }
        ],
        "benefits": [
            {"en": "Monthly food-grain entitlement (demo placeholder)", "kn": "ತಿಂಗಳ ಆಹಾರ ಧಾನ್ಯ ಸೌಲಭ್ಯ (ಡೆಮೊ)"}
        ],
        "requiredDocuments": [
            {"en": "Valid priority ration card (verify on official portal)", "kn": "ಮಾನ್ಯ ಆದ್ಯತಾ ಪಡಿತರ ಚೀಟಿ"}
        ],
        "applicationSteps": [
            {"en": "Check official portal instructions or visit local food office.", "kn": "ಅಧಿಕೃತ ಜಾಲತಾಣದಲ್ಲಿ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ."}
        ],
        "officialUrl": "https://example.gov.in/demo-mysuru-food-ration",
        "sourceTitle": "Demo Placeholder — Verify on official Karnataka portal",
        "lastVerifiedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "needs_review",
        "active": True,
        "coverage": "state",
        "districts": ["Mysuru", "ALL"],
        "isDemo": True,
    },
    "demo-scheme-food-meals": {
        "name": {
            "en": "[Demo] Community Subsidized Meal Access Program",
            "kn": "[ಡೆಮೊ] ಸಮುದಾಯ ರಿಯಾಯಿತಿ ಆಹಾರ ಕಾರ್ಯಕ್ರಮ",
        },
        "department": {
            "en": "Urban Local Welfare (Demo Placeholder)",
            "kn": "ನಗರ ಸ್ಥಳೀಯ ಕಲ್ಯಾಣ ವಿಭಾಗ (ಡೆಮೊ)",
        },
        "category": "food",
        "description": {
            "en": "Demo placeholder illustrating affordable cooked-meal centres for residents and workers in Mysuru.",
            "kn": "ಮೈಸೂರಿನ ನಿವಾಸಿಗಳು ಮತ್ತು ಕಾರ್ಮಿಕರಿಗೆ ಕಡಿಮೆ ದರದ ಸಿದ್ಧ ಆಹಾರ ಕೇಂದ್ರಗಳನ್ನು ತೋರಿಸುವ ಡೆಮೊ ದಾಖಲೆ.",
        },
        "authoritativeCriteriaText": "[DEMO PLACEHOLDER] Replace with verified municipal meal centre guidelines before publishing.",
        "eligibilityRules": [
            {
                "field": "foodSupportType",
                "op": "in",
                "value": ["cooked_meals", "both"],
                "label": {"en": "Seeking cooked meals", "kn": "ಸಿದ್ಧ ಆಹಾರದ ಅಗತ್ಯವಿದೆ"},
            }
        ],
        "benefits": [
            {"en": "Daily subsidized meal access (demo placeholder)", "kn": "ದೈನಂದಿನ ರಿಯಾಯಿತಿ ಆಹಾರ (ಡೆಮೊ)"}
        ],
        "requiredDocuments": [
            {"en": "Walk-in access / verify local guidelines", "kn": "ಸ್ಥಳೀಯ ಮಾರ್ಗಸೂಚಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ"}
        ],
        "applicationSteps": [
            {"en": "Locate nearest participating meal centre.", "kn": "ಹತ್ತಿರದ ಸೇವಾ ಕೇಂದ್ರವನ್ನು ಹುಡುಕಿ."}
        ],
        "officialUrl": "https://example.gov.in/demo-mysuru-meal-program",
        "sourceTitle": "Demo Placeholder — Verify on official portal",
        "lastVerifiedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "needs_review",
        "active": True,
        "coverage": "district",
        "districts": ["Mysuru"],
        "isDemo": True,
    },
    "demo-scheme-med-assurance": {
        "name": {
            "en": "[Demo] State Health Assurance & Cashless Care",
            "kn": "[ಡೆಮೊ] ರಾಜ್ಯ ಆರೋಗ್ಯ ಭದ್ರತಾ ಯೋಜನೆ",
        },
        "department": {
            "en": "Health & Family Welfare (Demo Placeholder)",
            "kn": "ಆರೋಗ್ಯ ಮತ್ತು ಕುಟುಂಬ ಕಲ್ಯಾಣ ಇಲಾಖೆ (ಡೆಮೊ)",
        },
        "category": "medicine",
        "description": {
            "en": "Demo placeholder illustrating public health coverage for eligible families seeking treatment and medicine support.",
            "kn": "ಚಿಕಿತ್ಸೆ ಮತ್ತು ಔಷಧಿ ಸಹಾಯ ಬಯಸುವ ಕುಟುಂಬಗಳಿಗೆ ಆರೋಗ್ಯ ಭದ್ರತೆ ತೋರಿಸುವ ಡೆಮೊ ದಾಖಲೆ.",
        },
        "authoritativeCriteriaText": "[DEMO PLACEHOLDER] Replace with verified AB-ArK / official health scheme criteria before publishing.",
        "eligibilityRules": [
            {
                "field": "rationCardType",
                "op": "in",
                "value": ["bpl_or_antyodaya", "apl"],
                "label": {"en": "Karnataka resident household", "kn": "ಕರ್ನಾಟಕ ನಿವಾಸಿ ಕುಟುಂಬ"},
            }
        ],
        "benefits": [
            {"en": "Hospitalization & essential treatment coverage (demo placeholder)", "kn": "ಆಸ್ಪತ್ರೆ ಮತ್ತು ಚಿಕಿತ್ಸಾ ವೆಚ್ಚ ನೆರವು (ಡೆಮೊ)"}
        ],
        "requiredDocuments": [
            {"en": "Ration card & identity proof (verify on official portal)", "kn": "ಪಡಿತರ ಚೀಟಿ ಮತ್ತು ಗುರುತಿನ ಚೀಟಿ"}
        ],
        "applicationSteps": [
            {"en": "Verify eligibility at official portal or empanelled help desk.", "kn": "ಅಧಿಕೃತ ಜಾಲತಾಣ ಅಥವಾ ಸಹಾಯ ಕೇಂದ್ರದಲ್ಲಿ ಪರಿಶೀಲಿಸಿ."}
        ],
        "officialUrl": "https://example.gov.in/demo-health-assurance",
        "sourceTitle": "Demo Placeholder — Verify on official Karnataka health portal",
        "lastVerifiedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "needs_review",
        "active": True,
        "coverage": "state",
        "districts": ["Mysuru", "ALL"],
        "isDemo": True,
    },
    "demo-scheme-med-generic": {
        "name": {
            "en": "[Demo] Affordable Generic Medicine Centres",
            "kn": "[ಡೆಮೊ] ಕೈಗೆಟುಕುವ ಜೆನೆರಿಕ್ ಔಷಧಿ ಕೇಂದ್ರಗಳು",
        },
        "department": {
            "en": "Pharmaceuticals & Public Health (Demo Placeholder)",
            "kn": "ಸಾರ್ವಜನಿಕ ಆರೋಗ್ಯ ವಿಭಾಗ (ಡೆಮೊ)",
        },
        "category": "medicine",
        "description": {
            "en": "Demo placeholder illustrating low-cost quality generic medicine outlets accessible with a valid prescription.",
            "kn": "ವೈದ್ಯರ ಚೀಟಿಯೊಂದಿಗೆ ಕಡಿಮೆ ದರದಲ್ಲಿ ಜೆನೆರಿಕ್ ಔಷಧಿ ಲಭ್ಯತೆಯನ್ನು ತೋರಿಸುವ ಡೆಮೊ ದಾಖಲೆ.",
        },
        "authoritativeCriteriaText": "[DEMO PLACEHOLDER] Replace with verified generic medicine centre criteria before publishing.",
        "eligibilityRules": [
            {
                "field": "hasDoctorPrescription",
                "op": "in",
                "value": ["yes"],
                "label": {"en": "Holds a valid doctor prescription", "kn": "ವೈದ್ಯರ ಪ್ರಿಸ್ಕ್ರಿಪ್ಷನ್ ಹೊಂದಿರಬೇಕು"},
            }
        ],
        "benefits": [
            {"en": "Reduced cost generic medicines (demo placeholder)", "kn": "ರಿಯಾಯಿತಿ ದರದ ಜೆನೆರಿಕ್ ಔಷಧಿಗಳು (ಡೆಮೊ)"}
        ],
        "requiredDocuments": [
            {"en": "Doctor prescription (do not upload to HealthBridge)", "kn": "ವೈದ್ಯರ ಪ್ರಿಸ್ಕ್ರಿಪ್ಷನ್"}
        ],
        "applicationSteps": [
            {"en": "Carry your prescription to an approved generic outlet.", "kn": "ಸಮೀಪದ ಜೆನೆರಿಕ್ ಔಷಧಿ ಕೇಂದ್ರಕ್ಕೆ ಭೇಟಿ ನೀಡಿ."}
        ],
        "officialUrl": "https://example.gov.in/demo-generic-medicine",
        "sourceTitle": "Demo Placeholder — Verify on official portal",
        "lastVerifiedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "needs_review",
        "active": True,
        "coverage": "national",
        "districts": ["Mysuru", "ALL"],
        "isDemo": True,
    },
}

DEMO_PROVIDERS = {
    "demo-provider-food-saraswathi": {
        "name": {"en": "Annapoorna Community Kitchen [Demo]", "kn": "ಅನ್ನಪೂರ್ಣ ಸಮುದಾಯ ಅಡುಗೆಮನೆ [ಡೆಮೊ]"},
        "description": {
            "en": "Simulated demo provider offering daily meal support in Saraswathipuram.",
            "kn": "ಸರಸ್ವತಿಪುರಂನಲ್ಲಿ ದೈನಂದಿನ ಆಹಾರ ಸಹಾಯ ನೀಡುವ ಡೆಮೊ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food"],
        "address": "100 Feet Road, Saraswathipuram, Mysuru (Demo Address)",
        "district": "Mysuru",
        "locality": "Saraswathipuram",
        "latitude": 12.2995,
        "longitude": 76.6345,
        "contactMethod": {"phone": "0821-0000001 (Demo)"},
        "availabilityStatus": "available",
        "availabilityUpdatedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "pending",
        "verificationNote": "Simulated demo provider for hackathon testing only.",
        "verificationSource": "Hackathon Demo Seed",
        "isDemo": True,
        "active": True,
    },
    "demo-provider-food-vijayanagar": {
        "name": {"en": "Kaveri Dry Ration Seva [Demo]", "kn": "ಕಾವೇರಿ ಒಣ ಪಡಿತರ ಸೇವಾ ಟ್ರಸ್ಟ್ [ಡೆಮೊ]"},
        "description": {
            "en": "Simulated demo provider distributing weekly dry-ration kits in Vijayanagar.",
            "kn": "ವಿಜಯನಗರದಲ್ಲಿ ವಾರದ ಒಣ ಪಡಿತರ ಕಿಟ್ ವಿತರಿಸುವ ಡೆಮೊ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food"],
        "address": "2nd Stage Main Road, Vijayanagar, Mysuru (Demo Address)",
        "district": "Mysuru",
        "locality": "Vijayanagar",
        "latitude": 12.3335,
        "longitude": 76.6186,
        "contactMethod": {"phone": "0821-0000002 (Demo)"},
        "availabilityStatus": "available",
        "availabilityUpdatedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "pending",
        "verificationNote": "Simulated demo provider for hackathon testing only.",
        "verificationSource": "Hackathon Demo Seed",
        "isDemo": True,
        "active": True,
    },
    "demo-provider-med-kuvempu": {
        "name": {"en": "Arogya Mitr Medicine Aid [Demo]", "kn": "ಆರೋಗ್ಯ ಮಿತ್ರ ಔಷಧಿ ನೆರವು ಕೇಂದ್ರ [ಡೆಮೊ]"},
        "description": {
            "en": "Simulated demo provider assisting with generic medicine access in Kuvempunagar.",
            "kn": "ಕುವೆಂಪುನಗರದಲ್ಲಿ ಜೆನೆರಿಕ್ ಔಷಧಿ ಸಹಾಯ ನೀಡುವ ಡೆಮೊ ಸಂಸ್ಥೆ.",
        },
        "categories": ["medicine"],
        "address": "Adichunchanagiri Road, Kuvempunagar, Mysuru (Demo Address)",
        "district": "Mysuru",
        "locality": "Kuvempunagar",
        "latitude": 12.2882,
        "longitude": 76.6258,
        "contactMethod": {"phone": "0821-0000003 (Demo)"},
        "availabilityStatus": "available",
        "availabilityUpdatedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "pending",
        "verificationNote": "Simulated demo provider for hackathon testing only.",
        "verificationSource": "Hackathon Demo Seed",
        "isDemo": True,
        "active": True,
    },
    "demo-provider-med-nazarbad": {
        "name": {"en": "Chamundi Patient Care Desk [Demo]", "kn": "ಚಾಮುಂಡಿ ರೋಗಿ ಸಹಾಯ ಕೇಂದ್ರ [ಡೆಮೊ]"},
        "description": {
            "en": "Simulated demo provider offering medicine cost guidance in Nazarbad.",
            "kn": "ನಜರ್‌ಬಾದ್‌ನಲ್ಲಿ ಔಷಧಿ ವೆಚ್ಚ ಮಾರ್ಗದರ್ಶನ ನೀಡುವ ಡೆಮೊ ಸಂಸ್ಥೆ.",
        },
        "categories": ["medicine"],
        "address": "Near Nazarbad Circle, Mysuru (Demo Address)",
        "district": "Mysuru",
        "locality": "Nazarbad",
        "latitude": 12.3078,
        "longitude": 76.6637,
        "contactMethod": {"phone": "0821-0000004 (Demo)"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "pending",
        "verificationNote": "Simulated demo provider for hackathon testing only.",
        "verificationSource": "Hackathon Demo Seed",
        "isDemo": True,
        "active": True,
    },
    "demo-provider-both-jayanagar": {
        "name": {"en": "Mysuru Sahaya Kendra [Demo]", "kn": "ಮೈಸೂರು ಸಹಾಯ ಕೇಂದ್ರ [ಡೆಮೊ]"},
        "description": {
            "en": "Simulated multi-category demo centre supporting both food and medicine referrals.",
            "kn": "ಆಹಾರ ಮತ್ತು ಔಷಧಿ ಎರಡಕ್ಕೂ ನೆರವು ನೀಡುವ ಡೆಮೊ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food", "medicine"],
        "address": "Jayanagar Main Road, Mysuru (Demo Address)",
        "district": "Mysuru",
        "locality": "Jayanagar",
        "latitude": 12.2869,
        "longitude": 76.6495,
        "contactMethod": {"phone": "0821-0000005 (Demo)"},
        "availabilityStatus": "available",
        "availabilityUpdatedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "pending",
        "verificationNote": "Simulated demo provider for hackathon testing only.",
        "verificationSource": "Hackathon Demo Seed",
        "isDemo": True,
        "active": True,
    },
    "demo-provider-nocords-gokulam": {
        "name": {"en": "Gokulam Relief Volunteer Group [Demo]", "kn": "ಗೋಕುಲಂ ಸ್ವಯಂಸೇವಾ ಗುಂಪು [ಡೆಮೊ]"},
        "description": {
            "en": "Simulated demo volunteer group without map coordinates to verify list fallback.",
            "kn": "ನಕ್ಷೆ ನಿರ್ದೇಶಾಂಕಗಳಿಲ್ಲದ ಪಟ್ಟಿ ಫಾಲ್‌ಬ್ಯಾಕ್ ಪರೀಕ್ಷೆಗಾಗಿ ಡೆಮೊ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food", "medicine"],
        "address": "Gokulam 3rd Stage, Mysuru (Demo Address)",
        "district": "Mysuru",
        "locality": "Gokulam",
        "latitude": None,
        "longitude": None,
        "contactMethod": {"phone": "0821-0000006 (Demo)"},
        "availabilityStatus": "available",
        "availabilityUpdatedAt": DEMO_VERIFIED_AT,
        "verificationStatus": "pending",
        "verificationNote": "Simulated demo provider without map coordinates.",
        "verificationSource": "Hackathon Demo Seed",
        "isDemo": True,
        "active": True,
    },
}


def seed_demo_catalogue(db=None) -> tuple[int, int]:
    """Upsert clearly labelled demo schemes and providers into PostgreSQL."""
    schemes_repo = SchemesRepository(db)
    providers_repo = ProvidersRepository(db)

    for scheme_slug, payload in DEMO_SCHEMES.items():
        schemes_repo.upsert_scheme(scheme_slug, payload)

    for provider_slug, payload in DEMO_PROVIDERS.items():
        providers_repo.upsert_provider(provider_slug, payload)

    return len(DEMO_SCHEMES), len(DEMO_PROVIDERS)


def provision_demo_users(db=None) -> int:
    """Optionally create demo Supabase Auth users and trusted PostgreSQL role profiles.

    Reads DEMO_ACCOUNT_PASSWORD from the environment; skips auth creation if unset.
    """
    password = os.getenv("DEMO_ACCOUNT_PASSWORD", "").strip()
    if not password:
        print("Skipping demo auth user provisioning (DEMO_ACCOUNT_PASSWORD is not set).")
        return 0

    from app.integrations.supabase_client import get_supabase_client
    from app.repositories.providers_repo import deterministic_provider_uuid
    from app.repositories.users_repo import UsersRepository

    client = get_supabase_client()
    users_repo = UsersRepository(db)

    demo_accounts = [
        {
            "email": "admin.demo@healthbridge.local",
            "displayName": "Demo Admin",
            "role": "admin",
        },
        {
            "email": "provider.food@healthbridge.local",
            "displayName": "Annapoorna Staff [Demo]",
            "role": "provider",
            "providerId": deterministic_provider_uuid("demo-provider-food-saraswathi"),
        },
        {
            "email": "provider.med@healthbridge.local",
            "displayName": "Arogya Mitr Staff [Demo]",
            "role": "provider",
            "providerId": deterministic_provider_uuid("demo-provider-med-kuvempu"),
        },
        {
            "email": "worker.demo@healthbridge.local",
            "displayName": "Demo Health Worker",
            "role": "health_worker",
        },
        {
            "email": "citizen.demo@healthbridge.local",
            "displayName": "Demo Citizen",
            "role": "citizen",
        },
    ]

    existing_users = client.auth.admin.list_users() or []
    by_email = {getattr(u, "email", None): u for u in existing_users}

    count = 0
    for account in demo_accounts:
        app_meta = {"role": account["role"]}
        if account.get("providerId"):
            app_meta["provider_id"] = account["providerId"]

        existing = by_email.get(account["email"])
        if existing:
            uid = existing.id
            client.auth.admin.update_user_by_id(
                uid,
                {
                    "app_metadata": app_meta,
                    "user_metadata": {"display_name": account["displayName"]},
                },
            )
        else:
            created = client.auth.admin.create_user(
                {
                    "email": account["email"],
                    "password": password,
                    "email_confirm": True,
                    "app_metadata": app_meta,
                    "user_metadata": {"display_name": account["displayName"]},
                }
            )
            uid = created.user.id

        profile = {
            "displayName": account["displayName"],
            "email": account["email"],
            "role": account["role"],
            "preferredLanguage": "en",
            "district": "Mysuru",
            "status": "active",
        }
        if account.get("providerId"):
            profile["providerId"] = account["providerId"]
        users_repo.upsert(uid, profile)
        count += 1

    return count


def main():
    load_dotenv(SERVER_DIR / ".env")
    app = create_app()
    with app.app_context():
        scheme_count, provider_count = seed_demo_catalogue()
        print(f"Seeded {scheme_count} demo schemes and {provider_count} demo providers.")
        if "--with-auth" in sys.argv:
            user_count = provision_demo_users()
            print(f"Provisioned {user_count} demo role accounts.")


if __name__ == "__main__":
    main()
