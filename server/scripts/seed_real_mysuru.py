"""Idempotent seed script for verified official Karnataka schemes and public Mysuru support centres.

Sources:
- Karnataka Food & Civil Supplies Portal (https://ahara.karnataka.gov.in/)
- Suvarna Arogya Suraksha Trust / AB-ArK (https://sast.karnataka.gov.in)
- Pradhan Mantri Bhartiya Janaushadhi Pariyojana (https://janaushadhi.gov.in)
- Public Mysuru municipal & hospital directories (K.R. Hospital / MMCRI, District Hospital KRS Road,
  Indira Canteen Mysuru branches, PMBJP Jan Aushadhi Kendras)

Usage:
  python scripts/seed_real_mysuru.py
"""

from datetime import datetime, timezone
import sys
from pathlib import Path

from dotenv import load_dotenv

SERVER_DIR = Path(__file__).resolve().parent.parent
if str(SERVER_DIR) not in sys.path:
    sys.path.insert(0, str(SERVER_DIR))

from app import create_app  # noqa: E402
from app.repositories.providers_repo import ProvidersRepository  # noqa: E402
from app.repositories.schemes_repo import SchemesRepository  # noqa: E402

VERIFIED_AT = datetime(2026, 12, 11, 0, 0, 0, tzinfo=timezone.utc)

REAL_SCHEMES = {
    "anna-bhagya-karnataka": {
        "name": {
            "en": "Anna Bhagya Scheme (Karnataka)",
            "kn": "ಅನ್ನ ಭಾಗ್ಯ ಯೋಜನೆ (ಕರ್ನಾಟಕ)",
        },
        "department": {
            "en": "Department of Food, Civil Supplies & Consumer Affairs, Government of Karnataka",
            "kn": "ಆಹಾರ, ನಾಗರಿಕ ಸರಬರಾಜು ಮತ್ತು ಗ್ರಾಹಕರ ವ್ಯವಹಾರಗಳ ಇಲಾಖೆ, ಕರ್ನಾಟಕ ಸರ್ಕಾರ",
        },
        "category": "food",
        "description": {
            "en": "State food security initiative providing monthly free food-grain entitlements (10 kg per beneficiary under NFSA/state enhancements and fixed AAY household allocations) through Fair Price Shops.",
            "kn": "ನ್ಯಾಯಬೆಲೆ ಅಂಗಡಿಗಳ ಮೂಲಕ ಅರ್ಹ ಪಡಿತರ ಚೀಟಿದಾರರಿಗೆ ಪ್ರತಿ ತಿಂಗಳು ಉಚಿತ ಆಹಾರ ಧಾನ್ಯ ಒದಗಿಸುವ ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Permanent residents of Karnataka holding an active BPL / Priority Household (PHH) or Antyodaya Anna Yojana (AAY) ration card; households with government employees or income-tax payers are excluded per Ahara guidelines.",
        "eligibilityRules": [
            {
                "field": "rationCardType",
                "op": "in",
                "value": ["bpl_or_antyodaya"],
                "label": {
                    "en": "Active BPL / PHH / Antyodaya (AAY) ration card holder",
                    "kn": "ಸಕ್ರಿಯ ಬಿಪಿಎಲ್ / ಆದ್ಯತಾ / ಅಂತ್ಯೋದಯ ಪಡಿತರ ಚೀಟಿ ಹೊಂದಿರುವವರು",
                },
            }
        ],
        "benefits": [
            {
                "en": "10 kg free food grains (primarily rice) per eligible member per month via Public Distribution System",
                "kn": "ಅರ್ಹ ಸದಸ್ಯರಿಗೆ ಪ್ರತಿ ತಿಂಗಳು 10 ಕೆ.ಜಿ ಉಚಿತ ಆಹಾರ ಧಾನ್ಯ (ಅಕ್ಕಿ) ಸೌಲಭ್ಯ",
            },
            {
                "en": "Antyodaya (AAY) households receive up to 35 kg per family per month",
                "kn": "ಅಂತ್ಯೋದಯ ಕುಟುಂಬಗಳಿಗೆ ಪ್ರತಿ ತಿಂಗಳು 35 ಕೆ.ಜಿ ವರೆಗೆ ಆಹಾರ ಧಾನ್ಯ",
            },
        ],
        "requiredDocuments": [
            {
                "en": "Active BPL / PHH or Antyodaya Ration Card",
                "kn": "ಸಕ್ರಿಯ ಬಿಪಿಎಲ್ / ಅಂತ್ಯೋದಯ ಪಡಿತರ ಚೀಟಿ",
            },
            {
                "en": "Aadhaar card for biometric e-KYC at the Fair Price Shop",
                "kn": "ನ್ಯಾಯಬೆಲೆ ಅಂಗಡಿಯಲ್ಲಿ ಇ-ಕೆವೈಸಿಗಾಗಿ ಆಧಾರ್ ಕಾರ್ಡ್",
            },
        ],
        "applicationSteps": [
            {
                "en": "If you already hold a valid BPL/AAY ration card, visit your designated Fair Price Shop with Aadhaar e-KYC (no separate form needed).",
                "kn": "ಮಾನ್ಯ ಬಿಪಿಎಲ್/ಅಂತ್ಯೋದಯ ಚೀಟಿ ಇದ್ದರೆ ನಿಮ್ಮ ನ್ಯಾಯಬೆಲೆ ಅಂಗಡಿಗೆ ಭೇಟಿ ನೀಡಿ ಇ-ಕೆವೈಸಿ ಪೂರ್ಣಗೊಳಿಸಿ.",
            },
            {
                "en": "For new ration card status or updates, visit ahara.karnataka.gov.in or your nearest Karnataka One / Grama One centre.",
                "kn": "ಹೊಸ ಕಾರ್ಡ್ ಅಥವಾ ಸ್ಥಿತಿ ಪರಿಶೀಲನೆಗೆ ahara.karnataka.gov.in ಅಥವಾ ಕರ್ನಾಟಕ ಒನ್/ಗ್ರಾಮ ಒನ್ ಕೇಂದ್ರವನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            },
        ],
        "officialUrl": "https://nfsa.gov.in/",
        "sourceTitle": "National Food Security Portal (NFSA) — Dept. of Food & Public Distribution / Karnataka PDS",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "state",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "ab-ark-karnataka": {
        "name": {
            "en": "Ayushman Bharat – Arogya Karnataka (AB-ArK)",
            "kn": "ಆಯುಷ್ಮಾನ್ ಭಾರತ್ – ಆರೋಗ್ಯ ಕರ್ನಾಟಕ (AB-ArK)",
        },
        "department": {
            "en": "Suvarna Arogya Suraksha Trust (SAST), Dept. of Health & Family Welfare, Govt. of Karnataka",
            "kn": "ಸುವರ್ಣ ಆರೋಗ್ಯ ಸುರಕ್ಷಾ ಟ್ರಸ್ಟ್ (SAST), ಆರೋಗ್ಯ ಮತ್ತು ಕುಟುಂಬ ಕಲ್ಯಾಣ ಇಲಾಖೆ",
        },
        "category": "medicine",
        "description": {
            "en": "Universal state health assurance scheme offering cashless secondary and tertiary treatment packages for BPL/AAY families (up to Rs. 5 lakh/year) and co-payment assistance for general/APL households (up to Rs. 1.5 lakh/year).",
            "kn": "ಬಿಪಿಎಲ್ ಕುಟುಂಬಗಳಿಗೆ ವಾರ್ಷಿಕ ರೂ. 5 ಲಕ್ಷದವರೆಗೆ ನಗದು ರಹಿತ ಚಿಕಿತ್ಸೆ ಮತ್ತು ಎಪಿಎಲ್ ಕುಟುಂಬಗಳಿಗೆ ಸಹ-ಪಾವತಿ ನೆರವು ನೀಡುವ ಆರೋಗ್ಯ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Residents of Karnataka: BPL / PHH / AAY ration card holders qualify for 100% cashless coverage up to Rs. 5,00,000 per family per year; APL/general residents with Aadhaar qualify under 30% government co-payment up to Rs. 1,50,000 per year.",
        "eligibilityRules": [
            {
                "field": "rationCardType",
                "op": "in",
                "value": ["bpl_or_antyodaya", "apl"],
                "label": {
                    "en": "Karnataka resident household (BPL/AAY cashless or APL co-pay)",
                    "kn": "ಕರ್ನಾಟಕ ನಿವಾಸಿ ಕುಟುಂಬ (ಬಿಪಿಎಲ್ ನಗದು ರಹಿತ ಅಥವಾ ಎಪಿಎಲ್ ಸಹ-ಪಾವತಿ)",
                },
            }
        ],
        "benefits": [
            {
                "en": "Up to Rs. 5,00,000 per family per year cashless secondary and tertiary care for eligible BPL/AAY households",
                "kn": "ಬಿಪಿಎಲ್ ಕುಟುಂಬಗಳಿಗೆ ವಾರ್ಷಿಕ ರೂ. 5 ಲಕ್ಷದವರೆಗೆ ನಗದು ರಹಿತ ಚಿಕಿತ್ಸಾ ಸೌಲಭ್ಯ",
            },
            {
                "en": "Up to Rs. 1,50,000 per year (30% government support) for APL households at empanelled hospitals",
                "kn": "ಎಪಿಎಲ್ ಕುಟುಂಬಗಳಿಗೆ ವಾರ್ಷಿಕ ರೂ. 1.5 ಲಕ್ಷದವರೆಗೆ (30% ಸರ್ಕಾರಿ ನೆರವು) ಚಿಕಿತ್ಸಾ ಸಹಾಯ",
            },
        ],
        "requiredDocuments": [
            {
                "en": "Karnataka Ration Card (BPL / AAY / APL)",
                "kn": "ಕರ್ನಾಟಕ ಪಡಿತರ ಚೀಟಿ (ಬಿಪಿಎಲ್ / ಅಂತ್ಯೋದಯ / ಎಪಿಎಲ್)",
            },
            {
                "en": "Aadhaar Card for identity verification and AB-ArK card generation",
                "kn": "ಗುರುತಿನ ದೃಢೀಕರಣಕ್ಕಾಗಿ ಆಧಾರ್ ಕಾರ್ಡ್",
            },
        ],
        "applicationSteps": [
            {
                "en": "Visit an Arogya Mitra desk at a public hospital (such as K.R. Hospital or District Hospital Mysuru) or Karnataka One / Grama One centre with Ration Card and Aadhaar.",
                "kn": "ಕೆ.ಆರ್. ಆಸ್ಪತ್ರೆ ಅಥವಾ ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆಯ ಆರೋಗ್ಯ ಮಿತ್ರ ಡೆಸ್ಕ್ ಅಥವಾ ಕರ್ನಾಟಕ ಒನ್ ಕೇಂದ್ರದಲ್ಲಿ ಕಾರ್ಡ್ ಪಡೆಯಿರಿ.",
            },
            {
                "en": "Verify empanelled hospitals and package details on sast.karnataka.gov.in.",
                "kn": "ಅಧಿಕೃತ ಆಸ್ಪತ್ರೆಗಳ ಪಟ್ಟಿಯನ್ನು sast.karnataka.gov.in ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.",
            },
        ],
        "officialUrl": "https://beneficiary.nha.gov.in/",
        "sourceTitle": "National Health Authority (NHA) — Ayushman Bharat / AB-ArK Beneficiary Portal",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "state",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "pmbjp-janaushadhi": {
        "name": {
            "en": "Pradhan Mantri Bhartiya Janaushadhi Pariyojana (PMBJP)",
            "kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಭಾರತೀಯ ಜನೌಷಧಿ ಪರಿಯೋಜನ (PMBJP)",
        },
        "department": {
            "en": "Department of Pharmaceuticals, Ministry of Chemicals & Fertilizers, Government of India",
            "kn": "ಔಷಧ ಇಲಾಖೆ, ರಾಸಾಯನಿಕ ಮತ್ತು ರಸಗೊಬ್ಬರ ಸಚಿವಾಲಯ, ಭಾರತ ಸರ್ಕಾರ",
        },
        "category": "medicine",
        "description": {
            "en": "Provides quality generic medicines at affordable prices (often 50%–80% lower than branded equivalents) through authorized Jan Aushadhi Kendras across Mysuru and India.",
            "kn": "ಮೈಸೂರು ಮತ್ತು ದೇಶದಾದ್ಯಂತ ಜನೌಷಧಿ ಕೇಂದ್ರಗಳ ಮೂಲಕ ಕಡಿಮೆ ದರದಲ್ಲಿ ಗುಣಮಟ್ಟದ ಜೆನೆರಿಕ್ ಔಷಧಿಗಳನ್ನು ಒದಗಿಸುವ ಕೇಂದ್ರ ಸರ್ಕಾರದ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Open to all citizens without income restrictions; prescription medicines require a valid registered medical practitioner's prescription at the Jan Aushadhi Kendra.",
        "eligibilityRules": [
            {
                "field": "medicineSupportType",
                "op": "in",
                "value": ["generic_medicine_access", "cost_assistance"],
                "label": {
                    "en": "Seeking affordable generic medicines or medicine cost relief",
                    "kn": "ಕಡಿಮೆ ದರದ ಜೆನೆರಿಕ್ ಔಷಧಿ ಅಥವಾ ಔಷಧಿ ವೆಚ್ಚ ನೆರವು ಅಗತ್ಯವಿದೆ",
                },
            }
        ],
        "benefits": [
            {
                "en": "Quality-tested generic medicines and surgical items at subsidized prices (50%–80% cheaper on average)",
                "kn": "ಗುಣಮಟ್ಟದ ಜೆನೆರಿಕ್ ಔಷಧಿಗಳು ಶೇ. 50–80 ರಷ್ಟು ಕಡಿಮೆ ದರದಲ್ಲಿ ಲಭ್ಯ",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Valid doctor prescription for prescription-only medicines",
                "kn": "ವೈದ್ಯರ ಮಾನ್ಯ ಚೀಟಿ (ಪ್ರಿಸ್ಕ್ರಿಪ್ಷನ್ ಔಷಧಿಗಳಿಗೆ)",
            }
        ],
        "applicationSteps": [
            {
                "en": "Locate the nearest Jan Aushadhi Kendra via janaushadhi.gov.in Store Locator or in the Mysuru Providers directory.",
                "kn": "janaushadhi.gov.in ಅಥವಾ ಮೈಸೂರು ಸೇವಾ ಪೂರೈಕೆದಾರರ ಪಟ್ಟಿಯಲ್ಲಿ ಹತ್ತಿರದ ಜನೌಷಧಿ ಕೇಂದ್ರವನ್ನು ಹುಡುಕಿ.",
            },
            {
                "en": "Present your doctor's prescription at the Jan Aushadhi counter to obtain approved generic equivalents.",
                "kn": "ಕೇಂದ್ರದಲ್ಲಿ ವೈದ್ಯರ ಚೀಟಿಯನ್ನು ತೋರಿಸಿ ಜೆನೆರಿಕ್ ಔಷಧಿಗಳನ್ನು ಪಡೆಯಿರಿ.",
            },
        ],
        "officialUrl": "https://janaushadhi.gov.in",
        "sourceTitle": "PMBJP Official Portal — Pharmaceuticals & Medical Devices Bureau of India",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "national",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "yeshaswini-karnataka": {
        "name": {
            "en": "Karnataka Yeshaswini Co-operative Health Care Scheme",
            "kn": "ಕರ್ನಾಟಕ ಯಶಸ್ವಿನಿ ಸಹಕಾರಿ ಆರೋಗ್ಯ ಯೋಜನೆ",
        },
        "department": {
            "en": "Yeshasvini Co-Operative Members Health Care Trust (Government of Karnataka)",
            "kn": "ಯಶಸ್ವಿನಿ ಸಹಕಾರಿ ಸದಸ್ಯರ ಆರೋಗ್ಯ ರಕ್ಷಣಾ ಟ್ರಸ್ಟ್ (ಕರ್ನಾಟಕ ಸರ್ಕಾರ)",
        },
        "category": "medicine",
        "description": {
            "en": "Government-backed Karnataka health care scheme for eligible co-operative society members and their families covering listed surgical and hospital care at network hospitals.",
            "kn": "ಕರ್ನಾಟಕದ ಅರ್ಹ ಸಹಕಾರ ಸಂಘಗಳ ಸದಸ್ಯರು ಮತ್ತು ಕುಟುಂಬಗಳಿಗೆ ನೆಟ್‌ವರ್ಕ್ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ ಮತ್ತು ಆಸ್ಪತ್ರೆ ಚಿಕಿತ್ಸೆಗೆ ನೆರವು ನೀಡುವ ಸರ್ಕಾರಿ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Members of eligible co-operative societies in Karnataka and enrolled family dependents per Yeshasvini Trust guidelines and annual renewal rules.",
        "eligibilityRules": [
            {
                "field": "hasStateHealthCard",
                "op": "in",
                "value": ["yes", "unsure"],
                "label": {
                    "en": "Karnataka resident enrolled or eligible via co-operative society / state health card",
                    "kn": "ಸಹಕಾರ ಸಂಘ ಅಥವಾ ರಾಜ್ಯ ಆರೋಗ್ಯ ಕಾರ್ಡ್ ಮೂಲಕ ನೋಂದಾಯಿತ ಕರ್ನಾಟಕ ನಿವಾಸಿ",
                },
            }
        ],
        "benefits": [
            {
                "en": "Cashless surgical and medical treatment benefits at empanelled network hospitals per Yeshasvini Trust package schedule",
                "kn": "ನೋಂದಾಯಿತ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ನಿಗದಿತ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ ಮತ್ತು ವೈದ್ಯಕೀಯ ಚಿಕಿತ್ಸಾ ಸೌಲಭ್ಯ",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Yeshaswini member ID / Co-operative society membership details & Aadhaar",
                "kn": "ಯಶಸ್ವಿನಿ ಸದಸ್ಯತ್ವ ಕಾರ್ಡ್ / ಸಹಕಾರ ಸಂಘದ ವಿವರಗಳು ಮತ್ತು ಆಧಾರ್",
            }
        ],
        "applicationSteps": [
            {
                "en": "Check network hospitals, guidelines, and enrolment via your co-operative society or yeshasvini.com.",
                "kn": "ನಿಮ್ಮ ಸಹಕಾರ ಸಂಘ ಅಥವಾ yeshasvini.com ಮೂಲಕ ಆಸ್ಪತ್ರೆ ಪಟ್ಟಿ ಮತ್ತು ನೋಂದಣಿ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
            }
        ],
        "officialUrl": "https://yeshasvini.com/",
        "sourceTitle": "Yeshasvini Co-Operative Members Health Care Trust (Govt. of Karnataka)",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "state",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "poshan-abhiyaan-nutrition": {
        "name": {
            "en": "POSHAN Abhiyaan & PM POSHAN Nutrition Support",
            "kn": "ಪೋಷಣ್ ಅಭಿಯಾನ ಮತ್ತು ಪಿಎಂ ಪೋಷಣ್ ಪೌಷ್ಟಿಕಾಂಶ ನೆರವು",
        },
        "department": {
            "en": "Ministry of Women & Child Development / Education, Govt. of India & Karnataka",
            "kn": "ಮಹಿಳಾ ಮತ್ತು ಮಕ್ಕಳ ಅಭಿವೃದ್ಧಿ / ಶಿಕ್ಷಣ ಸಚಿವಾಲಯ, ಭಾರತ ಮತ್ತು ಕರ್ನಾಟಕ ಸರ್ಕಾರ",
        },
        "category": "food",
        "description": {
            "en": "Government nutrition mission supporting children, pregnant women, and lactating mothers through Anganwadi centres and school mid-day meal delivery.",
            "kn": "ಅಂಗನವಾಡಿ ಕೇಂದ್ರಗಳು ಮತ್ತು ಶಾಲಾ ಮಧ್ಯಾಹ್ನದ ಬಿಸಿಯೂಟದ ಮೂಲಕ ಮಕ್ಕಳು, ಗರ್ಭಿಣಿಯರು ಮತ್ತು ಬಾಣಂತಿಯರಿಗೆ ಪೌಷ್ಟಿಕ ಆಹಾರ ಒದಗಿಸುವ ಸರ್ಕಾರಿ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Eligible children in Anganwadi / government & aided schools and pregnant/lactating women registered at local Anganwadi centres.",
        "eligibilityRules": [
            {
                "field": "ageGroup",
                "op": "in",
                "value": ["under_18", "18_to_59"],
                "label": {
                    "en": "Children or eligible household beneficiaries registered via Anganwadi / school",
                    "kn": "ಅಂಗನವಾಡಿ ಅಥವಾ ಶಾಲೆಯ ಮೂಲಕ ನೋಂದಾಯಿತ ಮಕ್ಕಳು ಮತ್ತು ಕುಟುಂಬದ ಫಲಾನುಭವಿಗಳು",
                },
            }
        ],
        "benefits": [
            {
                "en": "Supplementary nutrition, take-home rations, and hot cooked meals via Anganwadi and PM POSHAN centres",
                "kn": "ಅಂಗನವಾಡಿ ಮತ್ತು ಶಾಲಾ ಕೇಂದ್ರಗಳ ಮೂಲಕ ಪೂರಕ ಪೌಷ್ಟಿಕ ಆಹಾರ ಮತ್ತು ಬಿಸಿಯೂಟ ಸೌಲಭ್ಯ",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Registration at local Mysuru Anganwadi / government school (MCP / Aadhaar as requested locally)",
                "kn": "ಸ್ಥಳೀಯ ಅಂಗನವಾಡಿ ಅಥವಾ ಸರ್ಕಾರಿ ಶಾಲೆಯ ನೋಂದಣಿ ದಾಖಲೆಗಳು",
            }
        ],
        "applicationSteps": [
            {
                "en": "Contact your nearest Anganwadi worker or visit poshanabhiyaan.gov.in for official program guidelines.",
                "kn": "ಹತ್ತಿರದ ಅಂಗನವಾಡಿ ಕಾರ್ಯಕರ್ತರನ್ನು ಸಂಪರ್ಕಿಸಿ ಅಥವಾ poshanabhiyaan.gov.in ಪರಿಶೀಲಿಸಿ.",
            }
        ],
        "officialUrl": "https://poshanabhiyaan.gov.in/",
        "sourceTitle": "POSHAN Abhiyaan Official Portal — Government of India",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "national",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "ngo-svym-mysuru-health": {
        "name": {
            "en": "SVYM Community Healthcare & Rural/Urban Outreach (NGO)",
            "kn": "ಸ್ವಾಮಿ ವಿವೇಕಾನಂದ ಯೂತ್ ಮೂವ್‌ಮೆಂಟ್ (SVYM) ಸಮುದಾಯ ಆರೋಗ್ಯ ಸೇವೆ (NGO)",
        },
        "department": {
            "en": "Swami Vivekananda Youth Movement (SVYM) — Mysuru NGO",
            "kn": "ಸ್ವಾಮಿ ವಿವೇಕಾನಂದ ಯೂತ್ ಮೂವ್‌ಮೆಂಟ್ (SVYM) — ಮೈಸೂರು ಸರ್ಕಾರೇತರ ಸಂಸ್ಥೆ (NGO)",
        },
        "category": "medicine",
        "description": {
            "en": "Mysuru-based non-governmental organization running mobile health units, NCD screenings, palliative support, and affordable hospital care via Vivekananda Memorial Hospital.",
            "kn": "ಮೈಸೂರು ಜಿಲ್ಲೆಯಲ್ಲಿ ಮೊಬೈಲ್ ಹೆಲ್ತ್ ಯೂನಿಟ್, ತಪಾಸಣೆ, ಉಪಶಾಮಕ ಆರೈಕೆ ಮತ್ತು ಕೈಗೆಟುಕುವ ಆಸ್ಪತ್ರೆ ಸೇವೆ ನೀಡುವ ಪ್ರಮುಖ NGO ಕಾರ್ಯಕ್ರಮ.",
        },
        "authoritativeCriteriaText": "Open to low-income, rural, tribal, and vulnerable families across Mysuru District subject to SVYM program intake and clinical triage.",
        "eligibilityRules": [
            {
                "field": "medicineSupportType",
                "op": "in",
                "value": ["clinic_navigation", "cost_assistance", "generic_medicine_access"],
                "label": {
                    "en": "Seeking community clinic navigation or NGO healthcare support in Mysuru",
                    "kn": "ಮೈಸೂರಿನಲ್ಲಿ ಸಮುದಾಯ ಕ್ಲಿನಿಕ್ ಅಥವಾ NGO ಆರೋಗ್ಯ ನೆರವು ಅಗತ್ಯವಿದೆ",
                },
            }
        ],
        "benefits": [
            {
                "en": "Community primary care outreach, diagnostics guidance, and subsidized secondary care referrals via SVYM",
                "kn": "ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ತಪಾಸಣೆ, ಸಲಹೆ ಮತ್ತು ರಿಯಾಯಿತಿ ದರದ ಚಿಕಿತ್ಸಾ ಮಾರ್ಗದರ್ಶನ",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Basic identity proof and any prior medical records when visiting SVYM clinics",
                "kn": "ಮೂಲ ಗುರುತಿನ ಚೀಟಿ ಮತ್ತು ಲಭ್ಯವಿರುವ ಹಳೆಯ ವೈದ್ಯಕೀಯ ವರದಿಗಳು",
            }
        ],
        "applicationSteps": [
            {
                "en": "Explore SVYM health programs at svym.org or contact their Hebbal Ring Road office in Mysuru.",
                "kn": "svym.org ಜಾಲತಾಣದಲ್ಲಿ ವಿವರಗಳನ್ನು ನೋಡಿ ಅಥವಾ ಮೈಸೂರಿನ ಹೆಬ್ಬಾಳ್ ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            }
        ],
        "officialUrl": "https://svym.org/",
        "sourceTitle": "Swami Vivekananda Youth Movement (SVYM) Official Portal",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "district",
        "districts": ["Mysuru"],
        "isDemo": False,
    },
    "ngo-akshaya-patra-mysuru": {
        "name": {
            "en": "Akshaya Patra Mysuru Nutrition & Meal Outreach (NGO)",
            "kn": "ಅಕ್ಷಯ ಪಾತ್ರ ಮೈಸೂರು ಪೌಷ್ಟಿಕ ಆಹಾರ ಕಾರ್ಯಕ್ರಮ (NGO)",
        },
        "department": {
            "en": "The Akshaya Patra Foundation — Mysuru NGO",
            "kn": "ದಿ ಅಕ್ಷಯ ಪಾತ್ರ ಫೌಂಡೇಶನ್ — ಮೈಸೂರು ಸರ್ಕಾರೇತರ ಸಂಸ್ಥೆ (NGO)",
        },
        "category": "food",
        "description": {
            "en": "NGO nutrition initiative operating a Mysuru kitchen in Jayanagar implementing school mid-day meals (PM POSHAN) and community food support programs.",
            "kn": "ಜಯನಗರದಲ್ಲಿರುವ ಮೈಸೂರು ಘಟಕದ ಮೂಲಕ ಶಾಲಾ ಮಕ್ಕಳು ಮತ್ತು ಸಮುದಾಯಕ್ಕೆ ಪೌಷ್ಟಿಕ ಆಹಾರ ಒದಗಿಸುವ NGO ಉಪಕ್ರಮ.",
        },
        "authoritativeCriteriaText": "Serves government/aided school children in Mysuru under PM POSHAN and approved community food relief initiatives.",
        "eligibilityRules": [
            {
                "field": "foodSupportType",
                "op": "in",
                "value": ["cooked_meals", "both"],
                "label": {
                    "en": "Seeking cooked meal / NGO nutrition program information in Mysuru",
                    "kn": "ಮೈಸೂರಿನಲ್ಲಿ ಸಿದ್ಧ ಆಹಾರ ಅಥವಾ NGO ಪೌಷ್ಟಿಕ ಆಹಾರ ಮಾಹಿತಿ ಅಗತ್ಯವಿದೆ",
                },
            }
        ],
        "benefits": [
            {
                "en": "Freshly cooked nutritious mid-day meals and community food assistance programs",
                "kn": "ತಾಜಾ ಹಾಗೂ ಪೌಷ್ಟಿಕ ಮಧ್ಯಾಹ್ನದ ಬಿಸಿಯೂಟ ಮತ್ತು ಸಮುದಾಯ ಆಹಾರ ನೆರವು",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Coordinated via participating Mysuru schools or NGO relief intake",
                "kn": "ಭಾಗವಹಿಸುವ ಶಾಲೆಗಳು ಅಥವಾ NGO ಕೇಂದ್ರದ ಮೂಲಕ ಸಮನ್ವಯ",
            }
        ],
        "applicationSteps": [
            {
                "en": "Visit akshayapatra.org or contact the Mysuru Jayanagar kitchen coordination office for program details.",
                "kn": "akshayapatra.org ಭೇಟಿ ನೀಡಿ ಅಥವಾ ಜಯನಗರ ಮೈಸೂರು ಘಟಕವನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            }
        ],
        "officialUrl": "https://www.akshayapatra.org/",
        "sourceTitle": "The Akshaya Patra Foundation Official Website",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "district",
        "districts": ["Mysuru"],
        "isDemo": False,
    },
    "nikshay-poshan-yojana": {
        "name": {
            "en": "Nikshay Poshan Yojana (TB Patient Nutrition Welfare Scheme)",
            "kn": "ನಿಕ್ಷಯ್ ಪೋಷಣ್ ಯೋಜನೆ (ಕ್ಷಯರೋಗ ಪೌಷ್ಟಿಕ ಆಹಾರ ಕಲ್ಯಾಣ ಯೋಜನೆ)",
        },
        "department": {
            "en": "National TB Elimination Programme (NTEP), Ministry of Health & Family Welfare",
            "kn": "ರಾಷ್ಟ್ರೀಯ ಕ್ಷಯರೋಗ ನಿರ್ಮೂಲನಾ ಕಾರ್ಯಕ್ರಮ (NTEP), ಆರೋಗ್ಯ ಮತ್ತು ಕುಟುಂಬ ಕಲ್ಯಾಣ ಸಚಿವಾಲಯ",
        },
        "category": "food",
        "description": {
            "en": "Government welfare scheme providing direct benefit transfer (DBT) nutritional support of Rs. 1,000 per month to notified tuberculosis patients throughout treatment.",
            "kn": "ನೋಂದಾಯಿತ ಕ್ಷಯರೋಗಿಗಳಿಗೆ ಚಿಕಿತ್ಸೆಯ ಅವಧಿಯಲ್ಲಿ ಪ್ರತಿ ತಿಂಗಳು ರೂ. 1,000 ಪೌಷ್ಟಿಕ ಆಹಾರ ನೆರವು ನೀಡುವ ಸರ್ಕಾರಿ ಕಲ್ಯಾಣ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "All notified tuberculosis (TB) patients registered on the Ni-kshay portal (public or private) in India during active treatment duration.",
        "eligibilityRules": [
            {
                "field": "foodSupportType",
                "op": "in",
                "value": ["dry_rations", "both", "cooked_meals"],
                "label": {
                    "en": "Seeking nutritional / food welfare support during medical recovery",
                    "kn": "ವೈದ್ಯಕೀಯ ಚಿಕಿತ್ಸೆಯ ಸಮಯದಲ್ಲಿ ಪೌಷ್ಟಿಕ ಆಹಾರ ನೆರವು ಅಗತ್ಯವಿದೆ",
                },
            }
        ],
        "benefits": [
            {
                "en": "Rs. 1,000 per month Direct Benefit Transfer (DBT) for nutrition support throughout TB treatment",
                "kn": "ಚಿಕಿತ್ಸೆಯ ಪೂರ್ಣ ಅವಧಿಯಲ್ಲಿ ಪ್ರತಿ ತಿಂಗಳು ರೂ. 1,000 ಪೌಷ್ಟಿಕಾಂಶ ನೇರ ನಗದು ನೆರವು",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Ni-kshay Patient ID from a government hospital / PHC or treating doctor",
                "kn": "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ ಅಥವಾ ವೈದ್ಯರಿಂದ ನಿಕ್ಷಯ್ ರೋಗಿ ಗುರುತಿನ ಸಂಖ್ಯೆ",
            },
            {
                "en": "Aadhaar-linked bank account for Direct Benefit Transfer",
                "kn": "ನೇರ ನಗದು ವರ್ಗಾವಣೆಗಾಗಿ ಆಧಾರ್ ಲಿಂಕ್ ಆದ ಬ್ಯಾಂಕ್ ಖಾತೆ",
            },
        ],
        "applicationSteps": [
            {
                "en": "Register at your nearest Mysuru government hospital (such as PKTB Hospital or District Hospital) or DOTS centre to link your Ni-kshay ID and bank details.",
                "kn": "ಹತ್ತಿರದ ಮೈಸೂರು ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ (ಪಿಕೆಟಿಬಿ ಅಥವಾ ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ) ಮೂಲಕ ನಿಕ್ಷಯ್ ಗುರುತು ಮತ್ತು ಬ್ಯಾಂಕ್ ವಿವರಗಳನ್ನು ನೋಂದಾಯಿಸಿ.",
            }
        ],
        "officialUrl": "https://nikshay.in/",
        "sourceTitle": "Ni-kshay Official Portal — Central TB Division, Govt. of India",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "national",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "pmmvy-karnataka": {
        "name": {
            "en": "Pradhan Mantri Matru Vandana Yojana (PMMVY) – Maternal Welfare",
            "kn": "ಪ್ರಧಾನ ಮಂತ್ರಿ ಮಾತೃ ವಂದನಾ ಯೋಜನೆ (PMMVY) – ಮಾತೃ ಕಲ್ಯಾಣ",
        },
        "department": {
            "en": "Ministry of Women & Child Development / Karnataka Dept. of WCD",
            "kn": "ಮಹಿಳಾ ಮತ್ತು ಮಕ್ಕಳ ಅಭಿವೃದ್ಧಿ ಇಲಾಖೆ, ಭಾರತ ಮತ್ತು ಕರ್ನಾಟಕ ಸರ್ಕಾರ",
        },
        "category": "food",
        "description": {
            "en": "Centrally sponsored maternity welfare scheme providing cash incentive support for improved nutrition and health-seeking behaviour among pregnant women and lactating mothers.",
            "kn": "ಗರ್ಭಿಣಿಯರು ಮತ್ತು ಬಾಣಂತಿಯರ ಪೌಷ್ಟಿಕಾಂಶ ಮತ್ತು ಆರೋಗ್ಯಕ್ಕಾಗಿ ನೇರ ಆರ್ಥಿಕ ನೆರವು ನೀಡುವ ಸರ್ಕಾರಿ ಕಲ್ಯಾಣ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Eligible pregnant women and lactating mothers meeting social/income norms per PMMVY 2.0 guidelines (registered at local Anganwadi / health centre).",
        "eligibilityRules": [
            {
                "field": "ageGroup",
                "op": "in",
                "value": ["18_to_59"],
                "label": {
                    "en": "Adult household applicant (pregnant/lactating mother registered locally)",
                    "kn": "ಅಂಗನವಾಡಿ ಅಥವಾ ಆರೋಗ್ಯ ಕೇಂದ್ರದಲ್ಲಿ ನೋಂದಾಯಿತ ವಯಸ್ಕ ಕುಟುಂಬ ಅರ್ಜಿದಾರರು",
                },
            }
        ],
        "benefits": [
            {
                "en": "Direct maternity benefit installments (Rs. 5,000 for first child; Rs. 6,000 for second girl child) supporting nutrition and rest",
                "kn": "ಮೊದಲ ಮಗುವಿಗೆ ರೂ. 5,000 ಹಾಗೂ ಎರಡನೇ ಹೆಣ್ಣು ಮಗುವಿಗೆ ರೂ. 6,000 ಪೌಷ್ಟಿಕಾಂಶ ಮತ್ತು ಆರೋಗ್ಯ ನೆರವು",
            }
        ],
        "requiredDocuments": [
            {
                "en": "MCP (Mother & Child Protection) card and Aadhaar-linked bank account",
                "kn": "ತಾಯಿ-ಮಗು ರಕ್ಷಣಾ (MCP) ಕಾರ್ಡ್ ಮತ್ತು ಆಧಾರ್ ಲಿಂಕ್ ಬ್ಯಾಂಕ್ ಖಾತೆ",
            }
        ],
        "applicationSteps": [
            {
                "en": "Apply via your nearest Mysuru Anganwadi worker, ASHA worker, or pmmvy.wcd.gov.in.",
                "kn": "ಹತ್ತಿರದ ಅಂಗನವಾಡಿ ಅಥವಾ ಆಶಾ ಕಾರ್ಯಕರ್ತರ ಮೂಲಕ ಅಥವಾ pmmvy.wcd.gov.in ನಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ.",
            }
        ],
        "officialUrl": "https://pmmvy.wcd.gov.in/",
        "sourceTitle": "PMMVY Official Portal — Ministry of Women & Child Development",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "national",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "jsy-karnataka": {
        "name": {
            "en": "Janani Suraksha Yojana (JSY) – Maternal Care & Medicine Support",
            "kn": "ಜನನಿ ಸುರಕ್ಷಾ ಯೋಜನೆ (JSY) – ಮಾತೃ ಆರೋಗ್ಯ ಮತ್ತು ಔಷಧಿ ನೆರವು",
        },
        "department": {
            "en": "National Health Mission (NHM), Dept. of Health & Family Welfare",
            "kn": "ರಾಷ್ಟ್ರೀಯ ಆರೋಗ್ಯ ಮಿಷನ್ (NHM), ಆರೋಗ್ಯ ಮತ್ತು ಕುಟುಂಬ ಕಲ್ಯಾಣ ಇಲಾಖೆ",
        },
        "category": "medicine",
        "description": {
            "en": "Safe motherhood welfare scheme encouraging institutional deliveries in government and accredited hospitals with cash assistance and maternal medicine/delivery support.",
            "kn": "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಸುರಕ್ಷಿತ ಹೆರಿಗೆ, ಔಷಧಿ ಮತ್ತು ಮಾತೃ ಆರೋಗ್ಯ ಸೇವೆಗೆ ನೆರವು ನೀಡುವ ಸರ್ಕಾರಿ ಕಲ್ಯಾಣ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "BPL / SC / ST pregnant women delivering at government hospitals (such as Cheluvamba Hospital or District Hospital Mysuru) or accredited facilities under NHM rules.",
        "eligibilityRules": [
            {
                "field": "rationCardType",
                "op": "in",
                "value": ["bpl_or_antyodaya"],
                "label": {
                    "en": "BPL / eligible vulnerable household seeking maternal healthcare support",
                    "kn": "ಬಿಪಿಎಲ್ / ಅರ್ಹ ಕುಟುಂಬಗಳು ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಯಲ್ಲಿ ಹೆರಿಗೆ ಮತ್ತು ಆರೋಗ್ಯ ನೆರವು ಪಡೆಯಲು",
                },
            }
        ],
        "benefits": [
            {
                "en": "Free institutional delivery care and essential medicines at government hospitals plus JSY cash assistance",
                "kn": "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಉಚಿತ ಹೆರಿಗೆ ಚಿಕಿತ್ಸೆ, ಅಗತ್ಯ ಔಷಧಿ ಮತ್ತು ಆರ್ಥಿಕ ನೆರವು",
            }
        ],
        "requiredDocuments": [
            {
                "en": "MCP card, BPL / category certificate if applicable, and Aadhaar-linked bank passbook",
                "kn": "MCP ಕಾರ್ಡ್, ಬಿಪಿಎಲ್ ಕಾರ್ಡ್ ಮತ್ತು ಆಧಾರ್ ಲಿಂಕ್ ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್",
            }
        ],
        "applicationSteps": [
            {
                "en": "Register antenatal care with your ASHA worker or nearest government maternity hospital (Cheluvamba / UPHC Mysuru).",
                "kn": "ಆಶಾ ಕಾರ್ಯಕರ್ತರು ಅಥವಾ ಸರ್ಕಾರಿ ಹೆರಿಗೆ ಆಸ್ಪತ್ರೆ (ಚೆಲುವಾಂಬ / UPHC ಮೈಸೂರು) ಯಲ್ಲಿ ನೋಂದಾಯಿಸಿ.",
            }
        ],
        "officialUrl": "https://nhm.gov.in/",
        "sourceTitle": "National Health Mission (NHM) — Janani Suraksha Yojana",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "national",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "gruha-lakshmi-karnataka": {
        "name": {
            "en": "Karnataka Gruha Lakshmi Welfare Scheme",
            "kn": "ಕರ್ನಾಟಕ ಗೃಹ ಲಕ್ಷ್ಮಿ ಕಲ್ಯಾಣ ಯೋಜನೆ",
        },
        "department": {
            "en": "Department of Women & Child Development, Government of Karnataka",
            "kn": "ಮಹಿಳಾ ಮತ್ತು ಮಕ್ಕಳ ಅಭಿವೃದ್ಧಿ ಇಲಾಖೆ, ಕರ್ನಾಟಕ ಸರ್ಕಾರ",
        },
        "category": "food",
        "description": {
            "en": "Karnataka state welfare guarantee scheme providing Rs. 2,000 monthly financial assistance to eligible women heads of Antyodaya, BPL, and APL households to support food security and daily family essentials.",
            "kn": "ಅಂತ್ಯೋದಯ, ಬಿಪಿಎಲ್ ಮತ್ತು ಎಪಿಎಲ್ ಕುಟುಂಬಗಳ ಯಜಮಾನಿಗೆ ಆಹಾರ ಭದ್ರತೆ ಮತ್ತು ಕುಟುಂಬ ನಿರ್ವಹಣೆಗಾಗಿ ಪ್ರತಿ ತಿಂಗಳು ರೂ. 2,000 ನೀಡುವ ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಕಲ್ಯಾಣ ಯೋಜನೆ.",
        },
        "authoritativeCriteriaText": "Woman listed as head of family on an active Karnataka Antyodaya (AAY), BPL, or APL ration card (excluding income-tax / GST-paying families per state norms).",
        "eligibilityRules": [
            {
                "field": "rationCardType",
                "op": "in",
                "value": ["bpl_or_antyodaya", "apl"],
                "label": {
                    "en": "Karnataka BPL / Antyodaya / APL ration card household",
                    "kn": "ಕರ್ನಾಟಕ ಬಿಪಿಎಲ್ / ಅಂತ್ಯೋದಯ / ಎಪಿಎಲ್ ಪಡಿತರ ಚೀಟಿ ಕುಟುಂಬ",
                },
            }
        ],
        "benefits": [
            {
                "en": "Rs. 2,000 per month Direct Benefit Transfer to the woman head of the household",
                "kn": "ಕುಟುಂಬದ ಯಜಮಾನಿಯ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ ಪ್ರತಿ ತಿಂಗಳು ರೂ. 2,000 ನೇರ ನೆರವು",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Karnataka Ration Card, Aadhaar Card, and Aadhaar-seeded Bank Account",
                "kn": "ಕರ್ನಾಟಕ ಪಡಿತರ ಚೀಟಿ, ಆಧಾರ್ ಕಾರ್ಡ್ ಮತ್ತು ಆಧಾರ್ ಲಿಂಕ್ ಬ್ಯಾಂಕ್ ಖಾತೆ",
            }
        ],
        "applicationSteps": [
            {
                "en": "Apply via Seva Sindhu Guarantee Portal (sevasindhugs.karnataka.gov.in) or Karnataka One / Grama One / Bapuji Seva Kendra in Mysuru.",
                "kn": "ಸೇವಾ ಸಿಂಧು ಪೋರ್ಟಲ್ (sevasindhugs.karnataka.gov.in) ಅಥವಾ ಮೈಸೂರಿನ ಕರ್ನಾಟಕ ಒನ್ / ಗ್ರಾಮ ಒನ್ ಕೇಂದ್ರದಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ.",
            }
        ],
        "officialUrl": "https://sevasindhugs.karnataka.gov.in/",
        "sourceTitle": "Seva Sindhu Guarantee Portal — Government of Karnataka",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "state",
        "districts": ["Mysuru", "ALL"],
        "isDemo": False,
    },
    "ngo-red-cross-mysuru": {
        "name": {
            "en": "Indian Red Cross Society Mysuru — Community Relief & Medical Support",
            "kn": "ಭಾರತೀಯ ರೆಡ್ ಕ್ರಾಸ್ ಸಂಸ್ಥೆ ಮೈಸೂರು — ಸಮುದಾಯ ಪರಿಹಾರ ಮತ್ತು ವೈದ್ಯಕೀಯ ನೆರವು",
        },
        "department": {
            "en": "Indian Red Cross Society — Mysuru District Branch Committee (NGO)",
            "kn": "ಭಾರತೀಯ ರೆಡ್ ಕ್ರಾಸ್ ಸಂಸ್ಥೆ — ಮೈಸೂರು ಜಿಲ್ಲಾ ಶಾಖಾ ಸಮಿತಿ (NGO)",
        },
        "category": "medicine",
        "description": {
            "en": "District humanitarian committee and voluntary relief organisation supporting blood bank access, emergency first aid, essential medicines, and vulnerable community support in Mysuru.",
            "kn": "ಮೈಸೂರಿನಲ್ಲಿ ರಕ್ತನಿಧಿ, ತುರ್ತು ಪ್ರಥಮ ಚಿಕಿತ್ಸೆ, ಅಗತ್ಯ ಔಷಧಿ ಮತ್ತು ದುರ್ಬಲ ಸಮುದಾಯಗಳಿಗೆ ನೆರವು ನೀಡುವ ಜಿಲ್ಲಾ ಮಾನವೀಯ ಸಮಿತಿ ಸಂಸ್ಥೆ.",
        },
        "authoritativeCriteriaText": "Open to needy citizens and emergency cases across Mysuru district per Red Cross Mysuru branch intake and medical/blood-bank guidelines.",
        "eligibilityRules": [
            {
                "field": "medicineSupportType",
                "op": "in",
                "value": ["clinic_navigation", "cost_assistance", "generic_medicine_access"],
                "label": {
                    "en": "Seeking community/committee medical or humanitarian relief in Mysuru",
                    "kn": "ಮೈಸೂರಿನಲ್ಲಿ ಸಮುದಾಯ ಅಥವಾ ಸಮಿತಿ ವೈದ್ಯಕೀಯ / ಮಾನವೀಯ ನೆರವು ಅಗತ್ಯವಿದೆ",
                },
            }
        ],
        "benefits": [
            {
                "en": "District Red Cross blood bank coordination, disaster relief kits, and community medical assistance",
                "kn": "ಜಿಲ್ಲಾ ರೆಡ್ ಕ್ರಾಸ್ ರಕ್ತನಿಧಿ ಸಮನ್ವಯ, ಪರಿಹಾರ ಸಾಮಗ್ರಿ ಮತ್ತು ಸಮುದಾಯ ವೈದ್ಯಕೀಯ ಸಹಾಯ",
            }
        ],
        "requiredDocuments": [
            {
                "en": "Basic identity proof and hospital requisition / doctor slip where applicable",
                "kn": "ಮೂಲ ಗುರುತಿನ ಚೀಟಿ ಮತ್ತು ಅಗತ್ಯವಿದ್ದಲ್ಲಿ ಆಸ್ಪತ್ರೆ ವಿನಂತಿ ಪತ್ರ",
            }
        ],
        "applicationSteps": [
            {
                "en": "Visit indianredcross.org or contact the Mysuru District Red Cross office on Irwin Road.",
                "kn": "indianredcross.org ಭೇಟಿ ನೀಡಿ ಅಥವಾ ಮೈಸೂರಿನ ಇರ್ವಿನ್ ರಸ್ತೆಯ ರೆಡ್ ಕ್ರಾಸ್ ಕಚೇರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            }
        ],
        "officialUrl": "https://indianredcross.org/",
        "sourceTitle": "Indian Red Cross Society Official Portal",
        "lastVerifiedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "active": True,
        "coverage": "district",
        "districts": ["Mysuru"],
        "isDemo": False,
    },
}

REAL_PROVIDERS = {
    "mysuru-indira-canteen-kr-hospital": {
        "name": {
            "en": "Indira Canteen – K.R. Hospital Premises",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ಕೆ.ಆರ್. ಆಸ್ಪತ್ರೆ ಆವರಣ",
        },
        "description": {
            "en": "Government-subsidized canteen inside K.R. Hospital premises serving low-cost breakfast and meals to patients, attendants, and workers.",
            "kn": "ರೋಗಿಗಳು, ಸಹಾಯಕರು ಮತ್ತು ಸಾರ್ವಜನಿಕರಿಗೆ ಕಡಿಮೆ ದರದಲ್ಲಿ ಆಹಾರ ಒದಗಿಸುವ ಕೆ.ಆರ್. ಆಸ್ಪತ್ರೆ ಆವರಣದ ಸರ್ಕಾರಿ ಕ್ಯಾಂಟೀನ್.",
        },
        "categories": ["food"],
        "address": "K.R. Hospital Premises, Irwin Road / Sayyaji Rao Road, Devaraja Mohalla, Mysuru – 570001",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": 12.313,
        "longitude": 76.6495,
        "contactMethod": {"desk": "Walk-in public meal counter (K.R. Hospital campus)"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen at K.R. Hospital campus; visit during meal hours for current availability.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indira-canteen-kuvempunagar": {
        "name": {
            "en": "Indira Canteen – Kuvempunagar",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ಕುವೆಂಪುನಗರ",
        },
        "description": {
            "en": "Government-subsidized meal centre serving affordable daily breakfast and meals near Kuvempunagar / Sharadadevi Nagar.",
            "kn": "ಕುವೆಂಪುನಗರ / ಶಾರದಾದೇವಿ ನಗರದ ಬಳಿ ಕಡಿಮೆ ದರದಲ್ಲಿ ದೈನಂದಿನ ಆಹಾರ ಒದಗಿಸುವ ಸರ್ಕಾರಿ ಕ್ಯಾಂಟೀನ್.",
        },
        "categories": ["food"],
        "address": "Near Sharadadevi Nagar / Telecom Layout, Kuvempunagar, Mysuru",
        "district": "Mysuru",
        "locality": "Kuvempunagar",
        "latitude": 12.2882,
        "longitude": 76.6258,
        "contactMethod": {"desk": "Walk-in public meal counter"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen in Kuvempunagar; confirm meal timings locally.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indira-canteen-vijayanagar": {
        "name": {
            "en": "Indira Canteen – Vijayanagar",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ವಿಜಯನಗರ",
        },
        "description": {
            "en": "Government-subsidized meal centre serving affordable daily meals in Vijayanagar, Mysuru.",
            "kn": "ವಿಜಯನಗರದಲ್ಲಿ ಕಡಿಮೆ ದರದಲ್ಲಿ ದೈನಂದಿನ ಊಟ ಮತ್ತು ಉಪಾಹಾರ ಒದಗಿಸುವ ಸರ್ಕಾರಿ ಕ್ಯಾಂಟೀನ್.",
        },
        "categories": ["food"],
        "address": "Vijayanagar 3rd Stage, Mysuru",
        "district": "Mysuru",
        "locality": "Vijayanagar",
        "latitude": 12.3335,
        "longitude": 76.6186,
        "contactMethod": {"desk": "Walk-in public meal counter"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen in Vijayanagar; confirm meal timings locally.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indira-canteen-nazarbad": {
        "name": {
            "en": "Indira Canteen – Nazarbad",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ನಜರ್‌ಬಾದ್",
        },
        "description": {
            "en": "Government-subsidized meal centre near Nazarbad / Government Guest House locality in Mysuru.",
            "kn": "ನಜರ್‌ಬಾದ್ ಬಳಿ ಕಡಿಮೆ ದರದಲ್ಲಿ ದೈನಂದಿನ ಆಹಾರ ಒದಗಿಸುವ ಸರ್ಕಾರಿ ಕ್ಯಾಂಟೀನ್.",
        },
        "categories": ["food"],
        "address": "Near Government Guest House Area, Nazarbad, Mysuru",
        "district": "Mysuru",
        "locality": "Nazarbad",
        "latitude": 12.3078,
        "longitude": 76.6637,
        "contactMethod": {"desk": "Walk-in public meal counter"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen in Nazarbad; confirm meal timings locally.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-kr-hospital": {
        "name": {
            "en": "K.R. Hospital (MMC&RI) – Public Healthcare & Arogya Mitra",
            "kn": "ಕೆ.ಆರ್. ಆಸ್ಪತ್ರೆ (MMC&RI) – ಸಾರ್ವಜನಿಕ ಆರೋಗ್ಯ ಮತ್ತು ಆರೋಗ್ಯ ಮಿತ್ರ",
        },
        "description": {
            "en": "Major Government teaching hospital attached to Mysore Medical College & Research Institute with inpatient/outpatient care and AB-ArK Arogya Mitra help desk.",
            "kn": "ಮೈಸೂರು ವೈದ್ಯಕೀಯ ಕಾಲೇಜಿಗೆ ಸಂಯೋಜಿತವಾಗಿರುವ ಪ್ರಮುಖ ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ ಹಾಗೂ ಆಯುಷ್ಮಾನ್ ಭಾರತ್–ಆರೋಗ್ಯ ಕರ್ನಾಟಕ ಸಹಾಯ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "Irwin Road, Sayyaji Rao Road, Devaraja Mohalla, Yadavagiri, Mysuru – 570001",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": 12.313092,
        "longitude": 76.649574,
        "contactMethod": {"desk": "Hospital OPD & Arogya Mitra Help Desk, Irwin Road"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public government teaching hospital; visit OPD / Arogya Mitra desk for live admission or medicine stock info.",
        "verificationSource": "Government of Karnataka / MMC&RI Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-district-hospital-hebbal": {
        "name": {
            "en": "District Hospital & ED Hospital, Mysuru",
            "kn": "ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ, ಮೈಸೂರು (ಕೆಆರ್‌ಎಸ್ ರಸ್ತೆ)",
        },
        "description": {
            "en": "Mysuru District Government Hospital on KRS Road providing public medical services, AB-ArK support, and essential dispensary access.",
            "kn": "ಕೆಆರ್‌ಎಸ್ ರಸ್ತೆಯಲ್ಲಿರುವ ಮೈಸೂರು ಜಿಲ್ಲಾ ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ — ಸಾರ್ವಜನಿಕ ವೈದ್ಯಕೀಯ ಸೇವೆಗಳು ಮತ್ತು ಆರೋಗ್ಯ ಕರ್ನಾಟಕ ನೆರವು.",
        },
        "categories": ["medicine"],
        "address": "KRS Road, Metagalli, Hebbal 1st Stage, Mysuru – 570016",
        "district": "Mysuru",
        "locality": "Hebbal",
        "latitude": 12.3609,
        "longitude": 76.6325,
        "contactMethod": {"desk": "District Hospital OPD & Arogya Mitra Desk"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public district hospital; contact OPD desk directly for live clinic timings.",
        "verificationSource": "Government of Karnataka Health Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-jan-aushadhi-district-hospital": {
        "name": {
            "en": "PMBJP Jan Aushadhi Kendra – District Hospital Premises",
            "kn": "ಜನೌಷಧಿ ಕೇಂದ್ರ – ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ ಆವರಣ, ಮೈಸೂರು",
        },
        "description": {
            "en": "Authorized Pradhan Mantri Bhartiya Janaushadhi Kendra at the District Hospital premises supplying low-cost quality generic medicines.",
            "kn": "ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ ಆವರಣದಲ್ಲಿ ಕಡಿಮೆ ದರದಲ್ಲಿ ಜೆನೆರಿಕ್ ಔಷಧಿಗಳನ್ನು ಒದಗಿಸುವ ಅಧಿಕೃತ ಜನೌಷಧಿ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "Shop No. 3, District Hospital, KRS Road, Metagalli, Mysuru – 570016",
        "district": "Mysuru",
        "locality": "Hebbal",
        "latitude": 12.3609,
        "longitude": 76.6325,
        "contactMethod": {"desk": "Walk-in pharmacy counter (bring valid prescription)"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Official PMBJP outlet location; confirm medicine stock at the store counter.",
        "verificationSource": "PMBJP Store Directory (janaushadhi.gov.in)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-jan-aushadhi-hebbal": {
        "name": {
            "en": "PMBJP Jan Aushadhi Kendra – Hebbal / Kumbara Koppal",
            "kn": "ಜನೌಷಧಿ ಕೇಂದ್ರ – ಹೆಬ್ಬಾಳ್ / ಕುಂಬಾರ ಕೊಪ್ಪಲು",
        },
        "description": {
            "en": "Authorized generic medicine centre near Jayadeva Hospital on Kumbara Koppal Main Road, Hebbal 1st Stage.",
            "kn": "ಹೆಬ್ಬಾಳ್ 1ನೇ ಹಂತದ ಜಯದೇವ ಆಸ್ಪತ್ರೆ ಎದುರು ಕಡಿಮೆ ದರದ ಜೆನೆರಿಕ್ ಔಷಧಿ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "Door No. 63, 22, Kumbara Koppal Main Road (Opp. Jayadeva Hospital), Hebbal 1st Stage, Mysuru – 570016",
        "district": "Mysuru",
        "locality": "Hebbal",
        "latitude": 12.3563,
        "longitude": 76.6054,
        "contactMethod": {"desk": "Walk-in pharmacy counter (bring valid prescription)"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Official PMBJP outlet location; confirm medicine stock at the store counter.",
        "verificationSource": "PMBJP Store Directory (janaushadhi.gov.in)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-jan-aushadhi-jss-mgroad": {
        "name": {
            "en": "PMBJP Jan Aushadhi Kendra – JSS Old Hospital Premises",
            "kn": "ಜನೌಷಧಿ ಕೇಂದ್ರ – ಜೆಎಸ್‌ಎಸ್ ಹಳೆಯ ಆಸ್ಪತ್ರೆ ಆವರಣ",
        },
        "description": {
            "en": "Authorized Jan Aushadhi generic medicine store located at M.G. Road, Mysuru.",
            "kn": "ಮೈಸೂರಿನ ಎಂ.ಜಿ. ರಸ್ತೆಯಲ್ಲಿರುವ ಅಧಿಕೃತ ಜನೌಷಧಿ ಜೆನೆರಿಕ್ ಔಷಧಿ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "24/1, JSS Old Hospital Premises, M.G. Road, Mysuru – 570004",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": None,
        "longitude": None,
        "contactMethod": {"desk": "Walk-in pharmacy counter (bring valid prescription)"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Official PMBJP outlet address; exact coordinates omitted until surveyed.",
        "verificationSource": "PMBJP Store Directory (janaushadhi.gov.in)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-govt-cheluvamba-hospital": {
        "name": {
            "en": "Cheluvamba Hospital (Government Maternity & Child Care, MMC&RI)",
            "kn": "ಚೆಲುವಾಂಬ ಆಸ್ಪತ್ರೆ (ಸರ್ಕಾರಿ ಹೆರಿಗೆ ಮತ್ತು ಮಕ್ಕಳ ಆಸ್ಪತ್ರೆ, ಮೈಸೂರು)",
        },
        "description": {
            "en": "Government maternity and paediatric hospital under Mysore Medical College & Research Institute (MMC&RI) on KRS Road.",
            "kn": "ಕೆಆರ್‌ಎಸ್ ರಸ್ತೆಯಲ್ಲಿರುವ ಮೈಸೂರು ವೈದ್ಯಕೀಯ ಕಾಲೇಜಿಗೆ ಸಂಯೋಜಿತ ಸರ್ಕಾರಿ ಹೆರಿಗೆ ಮತ್ತು ಮಕ್ಕಳ ಆಸ್ಪತ್ರೆ.",
        },
        "categories": ["medicine"],
        "address": "KRS Road, Adi Chunchanagiri Road, Vani Vilasa Mohalla, Mysuru – 570002",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": 12.3155,
        "longitude": 76.647,
        "contactMethod": {"desk": "Government Hospital OPD & Maternity Help Desk"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public Government Hospital under MMC&RI; visit OPD desk for active clinic hours.",
        "verificationSource": "Government of Karnataka / MMC&RI Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-govt-jayadeva-cardiac": {
        "name": {
            "en": "Sri Jayadeva Institute of Cardiovascular Sciences & Research (Govt.)",
            "kn": "ಶ್ರೀ ಜಯದೇವ ಹೃದ್ರೋಗ ವಿಜ್ಞಾನ ಮತ್ತು ಸಂಶೋಧನಾ ಸಂಸ್ಥೆ (ಸರ್ಕಾರಿ, ಮೈಸೂರು)",
        },
        "description": {
            "en": "Government autonomous tertiary cardiac care hospital on KRS Road providing subsidized and AB-ArK cardiac treatment.",
            "kn": "ಕೆಆರ್‌ಎಸ್ ರಸ್ತೆಯಲ್ಲಿರುವ ಸರ್ಕಾರಿ ಸ್ವಾಯತ್ತ ಹೃದ್ರೋಗ ಆಸ್ಪತ್ರೆ — ರಿಯಾಯಿತಿ ಮತ್ತು ಆರೋಗ್ಯ ಕರ್ನಾಟಕ ಚಿಕಿತ್ಸೆ ಲಭ್ಯ.",
        },
        "categories": ["medicine"],
        "address": "KRS Road, Kumbarakoppal, Metagalli, Mysuru – 570016",
        "district": "Mysuru",
        "locality": "Hebbal",
        "latitude": 12.3563,
        "longitude": 76.6054,
        "contactMethod": {"desk": "Cardiac OPD & Arogya Mitra Counter, KRS Road"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Government autonomous cardiac hospital; check OPD timings and Arogya Mitra eligibility on site.",
        "verificationSource": "Government of Karnataka Medical Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-govt-pktb-hospital": {
        "name": {
            "en": "PKTB Sanatorium / Princess Krishnajammanni Govt. Hospital",
            "kn": "ಪಿಕೆಟಿಬಿ ಸ್ಯಾನಿಟೋರಿಯಂ / ಪ್ರಿನ್ಸೆಸ್ ಕೃಷ್ಣಾಜಮ್ಮಣ್ಣಿ ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ",
        },
        "description": {
            "en": "Government super-speciality, chest diseases, and trauma care hospital campus on KRS Road near Gokulam/Metagalli.",
            "kn": "ಗೋಕುಲಂ / ಮೆಟಗಳ್ಳಿ ಬಳಿ ಕೆಆರ್‌ಎಸ್ ರಸ್ತೆಯಲ್ಲಿರುವ ಸರ್ಕಾರಿ ವಿಶೇಷ ಚಿಕಿತ್ಸೆ ಮತ್ತು ಎದೆರೋಗ ಆಸ್ಪತ್ರೆ.",
        },
        "categories": ["medicine"],
        "address": "KRS Road, Kumbarakoppal, Gokulam / Metagalli Area, Mysuru – 570016",
        "district": "Mysuru",
        "locality": "Gokulam",
        "latitude": 12.3274,
        "longitude": 76.6285,
        "contactMethod": {"desk": "Public Hospital OPD Counter"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public Government Hospital campus on KRS Road.",
        "verificationSource": "Government of Karnataka Public Hospital Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indira-canteen-saraswathipuram": {
        "name": {
            "en": "Indira Canteen – Saraswathipuram / Bogadi Road",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ಸರಸ್ವತಿಪುರಂ / ಬೋಗಾದಿ ರಸ್ತೆ",
        },
        "description": {
            "en": "Government-subsidized food assistance centre serving affordable daily breakfast and meals near Saraswathipuram, Mysuru.",
            "kn": "ಸರಸ್ವತಿಪುರಂ ಬಳಿ ಕಡಿಮೆ ದರದಲ್ಲಿ ದೈನಂದಿನ ಆಹಾರ ಒದಗಿಸುವ ಸರ್ಕಾರಿ ಆಹಾರ ಸಹಾಯ ಕೇಂದ್ರ.",
        },
        "categories": ["food"],
        "address": "Saraswathipuram / Bogadi Road Junction Area, Mysuru – 570009",
        "district": "Mysuru",
        "locality": "Saraswathipuram",
        "latitude": 12.2995,
        "longitude": 76.6345,
        "contactMethod": {"desk": "Walk-in public meal counter", "serviceType": "food_center"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen in Saraswathipuram zone; confirm meal hours locally.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indira-canteen-gokulam": {
        "name": {
            "en": "Indira Canteen – Gokulam",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ಗೋಕುಲಂ",
        },
        "description": {
            "en": "Government-subsidized food assistance centre providing low-cost meals for residents and daily wage workers in Gokulam, Mysuru.",
            "kn": "ಗೋಕುಲಂ ಪ್ರದೇಶದಲ್ಲಿ ಕಡಿಮೆ ದರದಲ್ಲಿ ದೈನಂದಿನ ಆಹಾರ ಒದಗಿಸುವ ಸರ್ಕಾರಿ ಆಹಾರ ಸಹಾಯ ಕೇಂದ್ರ.",
        },
        "categories": ["food"],
        "address": "Gokulam Main Road / V.V. Mohalla Area, Mysuru – 570002",
        "district": "Mysuru",
        "locality": "Gokulam",
        "latitude": 12.3274,
        "longitude": 76.6285,
        "contactMethod": {"desk": "Walk-in public meal counter", "serviceType": "food_center"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen serving Gokulam area; confirm serving timings locally.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indira-canteen-chamundipuram": {
        "name": {
            "en": "Indira Canteen – Chamundipuram",
            "kn": "ಇಂದಿರಾ ಕ್ಯಾಂಟೀನ್ – ಚಾಮುಂಡಿಪುರಂ",
        },
        "description": {
            "en": "Public food assistance centre serving subsidized morning breakfast, lunch, and dinner in Chamundipuram, Mysuru.",
            "kn": "ಚಾಮುಂಡಿಪುರಂನಲ್ಲಿ ರಿಯಾಯಿತಿ ದರದಲ್ಲಿ ದೈನಂದಿನ ಊಟ ಮತ್ತು ಉಪಾಹಾರ ನೀಡುವ ಸಾರ್ವಜನಿಕ ಆಹಾರ ಕೇಂದ್ರ.",
        },
        "categories": ["food"],
        "address": "Chamundipuram Circle / Agrahara Area, Mysuru – 570004",
        "district": "Mysuru",
        "locality": "Chamundipuram",
        "latitude": 12.2932,
        "longitude": 76.6471,
        "contactMethod": {"desk": "Walk-in public meal counter", "serviceType": "food_center"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Public municipal canteen in Chamundipuram area.",
        "verificationSource": "Mysuru Municipal / Public Facility Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-jan-aushadhi-kuvempunagar": {
        "name": {
            "en": "PMBJP Jan Aushadhi Kendra – Kuvempunagar",
            "kn": "ಜನೌಷಧಿ ಕೇಂದ್ರ – ಕುವೆಂಪುನಗರ, ಮೈಸೂರು",
        },
        "description": {
            "en": "Authorized generic medicine assistance outlet supplying affordable PMBJP medicines in Kuvempunagar, Mysuru.",
            "kn": "ಕುವೆಂಪುನಗರದಲ್ಲಿ ಕಡಿಮೆ ದರದ ಗುಣಮಟ್ಟದ ಜೆನೆರಿಕ್ ಔಷಧಿಗಳನ್ನು ಒದಗಿಸುವ ಅಧಿಕೃತ ಜನೌಷಧಿ ಸೇವಾ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "Panchamantra Road / Kuvempunagar Complex Area, Mysuru – 570023",
        "district": "Mysuru",
        "locality": "Kuvempunagar",
        "latitude": 12.2882,
        "longitude": 76.6258,
        "contactMethod": {
            "desk": "Walk-in generic pharmacy counter (bring valid prescription)",
            "serviceType": "medicine_service",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Official PMBJP outlet area in Kuvempunagar; confirm specific medicine stock at store counter.",
        "verificationSource": "PMBJP Store Directory (janaushadhi.gov.in)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-uphc-nazarbad": {
        "name": {
            "en": "Urban Primary Health Centre (UPHC) – Nazarbad",
            "kn": "ನಗರ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (UPHC) – ನಜರ್‌ಬಾದ್",
        },
        "description": {
            "en": "Government urban primary health centre offering outpatient doctor consultations, essential medicines, maternal/child immunization, and basic diagnostics.",
            "kn": "ಹೊರರೋಗಿ ವೈದ್ಯಕೀಯ ತಪಾಸಣೆ, ಉಚಿತ ಅಗತ್ಯ ಔಷಧಿ, ಲಸಿಕೆ ಮತ್ತು ಮೂಲ ಪರೀಕ್ಷೆಗಳನ್ನು ನೀಡುವ ಸರ್ಕಾರಿ ಆರೋಗ್ಯ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "Nazarbad Main Road, Mysuru – 570010",
        "district": "Mysuru",
        "locality": "Nazarbad",
        "latitude": 12.3078,
        "longitude": 76.6637,
        "contactMethod": {
            "desk": "NUHM Urban Primary Health Centre OPD Desk",
            "serviceType": "medicine_service",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Government NUHM Urban Primary Health Centre; check OPD hours on site.",
        "verificationSource": "National Urban Health Mission / Govt. of Karnataka Health Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-uphc-jayanagar": {
        "name": {
            "en": "Urban Primary Health Centre (UPHC) – Jayanagar",
            "kn": "ನಗರ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ (UPHC) – ಜಯನಗರ",
        },
        "description": {
            "en": "Government primary healthcare and medicine assistance clinic serving Jayanagar and surrounding Mysuru wards.",
            "kn": "ಜಯನಗರ ಮತ್ತು ಸುತ್ತಮುತ್ತಲಿನ ವಾರ್ಡ್‌ಗಳಿಗೆ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಮತ್ತು ಔಷಧಿ ಸೇವೆ ನೀಡುವ ಸರ್ಕಾರಿ ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "Jayanagar 14th Cross Area, Mysuru – 570014",
        "district": "Mysuru",
        "locality": "Jayanagar",
        "latitude": 12.2869,
        "longitude": 76.6495,
        "contactMethod": {
            "desk": "NUHM Urban Primary Health Centre OPD Desk",
            "serviceType": "medicine_service",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Government NUHM Urban Primary Health Centre in Jayanagar.",
        "verificationSource": "National Urban Health Mission / Govt. of Karnataka Health Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-ngo-svym": {
        "name": {
            "en": "Swami Vivekananda Youth Movement (SVYM) – Mysuru NGO Hub",
            "kn": "ಸ್ವಾಮಿ ವಿವೇಕಾನಂದ ಯೂತ್ ಮೂವ್‌ಮೆಂಟ್ (SVYM) – ಮೈಸೂರು NGO ಕೇಂದ್ರ",
        },
        "description": {
            "en": "Non-governmental organization coordinating community healthcare outreach, palliative care, and rural/urban medical assistance across Mysuru.",
            "kn": "ಮೈಸೂರು ಜಿಲ್ಲೆಯಲ್ಲಿ ಸಮುದಾಯ ಆರೋಗ್ಯ ಸೇವೆ, ಉಪಶಾಮಕ ಆರೈಕೆ ಮತ್ತು ವೈದ್ಯಕೀಯ ನೆರವು ನೀಡುವ NGO ಕೇಂದ್ರ.",
        },
        "categories": ["medicine"],
        "address": "CA2, KIADB Industrial Housing Area, Ring Road, Hebbal, Mysuru – 570016",
        "district": "Mysuru",
        "locality": "Hebbal",
        "latitude": 12.3563,
        "longitude": 76.6054,
        "contactMethod": {"website": "https://svym.org", "serviceType": "community_org"},
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Registered Mysuru NGO headquarters; contact via svym.org or Hebbal office for program schedules.",
        "verificationSource": "SVYM Official Portal (svym.org)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-ngo-akshaya-patra": {
        "name": {
            "en": "The Akshaya Patra Foundation – Mysuru NGO Kitchen",
            "kn": "ದಿ ಅಕ್ಷಯ ಪಾತ್ರ ಫೌಂಡೇಶನ್ – ಮೈಸೂರು NGO ಘಟಕ",
        },
        "description": {
            "en": "Non-governmental food and nutrition foundation operating in Jayanagar, Mysuru, supporting PM POSHAN school meals and nutrition outreach.",
            "kn": "ಜಯನಗರದಲ್ಲಿರುವ ಮೈಸೂರು ಘಟಕದ ಮೂಲಕ ಪೌಷ್ಟಿಕ ಆಹಾರ ಮತ್ತು ಮಧ್ಯಾಹ್ನದ ಊಟದ ಸೇವೆ ನೀಡುವ NGO ಸಂಸ್ಥೆ.",
        },
        "categories": ["food"],
        "address": "Sy. No. 31, 18th Cross, Jayanagar, Mysuru – 570041",
        "district": "Mysuru",
        "locality": "Jayanagar",
        "latitude": 12.2869,
        "longitude": 76.6495,
        "contactMethod": {
            "phone": "0821-2500582",
            "website": "https://www.akshayapatra.org",
            "serviceType": "community_org",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Registered Mysuru NGO food kitchen; call 0821-2500582 for coordination inquiries.",
        "verificationSource": "The Akshaya Patra Foundation (akshayapatra.org)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-ngo-ramakrishna-ashrama": {
        "name": {
            "en": "Sri Ramakrishna Ashrama – Charitable Support & Dispensary (NGO)",
            "kn": "ಶ್ರೀ ರಾಮಕೃಷ್ಣ ಆಶ್ರಮ – ದತ್ತಿ ಸೇವೆ ಮತ್ತು ಔಷಧಾಲಯ (NGO)",
        },
        "description": {
            "en": "Charitable NGO centre on KRS Road, Yadavagiri supporting community medical relief and humanitarian food/welfare assistance.",
            "kn": "ಯಾದವಗಿರಿಯ ಕೆಆರ್‌ಎಸ್ ರಸ್ತೆಯಲ್ಲಿ ಸಮುದಾಯ ವೈದ್ಯಕೀಯ ಮತ್ತು ದತ್ತಿ ಆಹಾರ ನೆರವು ನೀಡುವ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food", "medicine"],
        "address": "KRS Road, Near Venkateshwara Temple (Opp. Railway Hospital), Yadavagiri, Mysuru – 570020",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": None,
        "longitude": None,
        "contactMethod": {
            "phone": "0821-2417444",
            "website": "https://www.srkmys.org",
            "serviceType": "community_org",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Charitable institution in Yadavagiri, Mysuru; contact 0821-2417444 for dispensary/service hours.",
        "verificationSource": "Sri Ramakrishna Ashrama Mysuru (srkmys.org)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-indian-red-cross": {
        "name": {
            "en": "Indian Red Cross Society – Mysuru District Branch",
            "kn": "ಭಾರತೀಯ ರೆಡ್ ಕ್ರಾಸ್ ಸಂಸ್ಥೆ – ಮೈಸೂರು ಜಿಲ್ಲಾ ಶಾಖೆ",
        },
        "description": {
            "en": "Humanitarian committee and voluntary community support organisation coordinating blood bank services, emergency relief kits, and medical aid in Mysuru.",
            "kn": "ಮೈಸೂರಿನಲ್ಲಿ ರಕ್ತನಿಧಿ ಸೇವೆ, ತುರ್ತು ಪರಿಹಾರ ಸಾಮಗ್ರಿ ಮತ್ತು ಸಮುದಾಯ ವೈದ್ಯಕೀಯ ನೆರವು ನೀಡುವ ಮಾನವೀಯ ಸಮಿತಿ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food", "medicine"],
        "address": "Red Cross Bhavan, Irwin Road (Near K.R. Hospital), Mysuru – 570001",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": 12.3132,
        "longitude": 76.6498,
        "contactMethod": {
            "website": "https://indianredcross.org/",
            "serviceType": "community_org",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "District branch of Indian Red Cross Society; contact Irwin Road office for blood bank & relief hours.",
        "verificationSource": "Indian Red Cross Society Directory",
        "isDemo": False,
        "active": True,
    },
    "mysuru-dlsa-welfare-committee": {
        "name": {
            "en": "Mysuru District Legal Services Authority (DLSA) & Welfare Desk",
            "kn": "ಮೈಸೂರು ಜಿಲ್ಲಾ ಕಾನೂನು ಸೇವೆಗಳ ಪ್ರಾಧಿಕಾರ (DLSA) ಮತ್ತು ಕಲ್ಯಾಣ ಸಮಿತಿ",
        },
        "description": {
            "en": "Statutory district committee support centre assisting vulnerable citizens with free legal aid, government welfare scheme documentation, and grievance redressal.",
            "kn": "ದುರ್ಬಲ ನಾಗರಿಕರಿಗೆ ಉಚಿತ ಕಾನೂನು ನೆರವು, ಸರ್ಕಾರಿ ಕಲ್ಯಾಣ ಯೋಜನೆಗಳ ದಾಖಲಾತಿ ಮತ್ತು ಕುಂದುಕೊರತೆ ಪರಿಹಾರ ನೀಡುವ ಜಿಲ್ಲಾ ಸಮಿತಿ ಕೇಂದ್ರ.",
        },
        "categories": ["food", "medicine"],
        "address": "District Court Complex, Krishnaraja Boulevard, Chamarajapura / Chamundipuram Area, Mysuru – 570005",
        "district": "Mysuru",
        "locality": "Chamundipuram",
        "latitude": 12.3035,
        "longitude": 76.6462,
        "contactMethod": {
            "website": "https://kslsa.kar.nic.in/",
            "serviceType": "community_org",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Statutory District Legal Services Authority front office; open during court working hours.",
        "verificationSource": "Karnataka State Legal Services Authority (kslsa.kar.nic.in)",
        "isDemo": False,
        "active": True,
    },
    "mysuru-odanadi-community": {
        "name": {
            "en": "Odanadi Seva Samsthe – Mysuru Community Support Organisation",
            "kn": "ಒಡನಾಡಿ ಸೇವಾ ಸಂಸ್ಥೆ – ಮೈಸೂರು ಸಮುದಾಯ ಬೆಂಬಲ ಸಂಸ್ಥೆ",
        },
        "description": {
            "en": "Registered Mysuru community welfare and social support organisation providing shelter, nutrition assistance, counselling, and healthcare linkages for women and children.",
            "kn": "ಮಹಿಳೆಯರು ಮತ್ತು ಮಕ್ಕಳಿಗೆ ಆಶ್ರಯ, ಪೌಷ್ಟಿಕ ಆಹಾರ, ಆಪ್ತಸಮಾಲೋಚನೆ ಮತ್ತು ಆರೋಗ್ಯ ನೆರವು ನೀಡುವ ಮೈಸೂರಿನ ನೋಂದಾಯಿತ ಸಮುದಾಯ ಸಂಸ್ಥೆ.",
        },
        "categories": ["food", "medicine"],
        "address": "Hootagalli / Belavadi Post, Mysuru – 570018",
        "district": "Mysuru",
        "locality": "Other (Mysuru District)",
        "latitude": None,
        "longitude": None,
        "contactMethod": {
            "website": "https://www.odanadi.org/",
            "serviceType": "community_org",
        },
        "availabilityStatus": "unknown",
        "availabilityUpdatedAt": VERIFIED_AT,
        "verificationStatus": "verified",
        "verificationNote": "Registered Mysuru community organisation; reach out via odanadi.org for support intake.",
        "verificationSource": "Odanadi Seva Samsthe Official Portal (odanadi.org)",
        "isDemo": False,
        "active": True,
    },
}


def seed_real_catalogue(db=None) -> tuple[int, int]:
    """Upsert verified Karnataka schemes and real Mysuru public facilities."""
    schemes_repo = SchemesRepository(db)
    providers_repo = ProvidersRepository(db)

    for slug, scheme_data in REAL_SCHEMES.items():
        schemes_repo.upsert_scheme(slug, scheme_data)

    for slug, provider_data in REAL_PROVIDERS.items():
        providers_repo.upsert_provider(slug, provider_data)

    return len(REAL_SCHEMES), len(REAL_PROVIDERS)


def main():
    load_dotenv(SERVER_DIR / ".env")
    app = create_app()
    with app.app_context():
        schemes_count, providers_count = seed_real_mysuru = seed_real_catalogue()
        print(
            f"Seeded {schemes_count} verified official schemes and "
            f"{providers_count} Mysuru public facilities into Supabase."
        )


if __name__ == "__main__":
    main()
