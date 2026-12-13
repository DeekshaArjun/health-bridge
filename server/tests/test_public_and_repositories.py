"""Tests for PostgreSQL repositories, validation, and public browsing."""

from datetime import datetime, timezone
import pytest

from app.repositories.confirmations_repo import ConfirmationsRepository
from app.repositories.consents_repo import ConsentsRepository
from app.repositories.providers_repo import deterministic_provider_uuid
from app.repositories.referrals_repo import ReferralEventsRepository, ReferralsRepository
from app.repositories.schemes_repo import SchemesRepository, deterministic_scheme_uuid
from app.utils.errors import ConflictError, ValidationError
from app.validation.validators import validate_need_payload, validate_provider_record, validate_scheme_record
from scripts.seed_demo import seed_demo_catalogue
from scripts.seed_real_mysuru import seed_real_catalogue
from tests.conftest import CITIZEN_1_ID, PROVIDER_FOOD_ORG_ID


def test_public_categories_exposes_mvp_and_extensible_categories(client):
    res = client.get("/api/v1/categories")
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["defaultDistrict"] == "Mysuru"
    assert "Saraswathipuram" in data["localities"]
    by_id = {c["id"]: c for c in data["categories"]}
    assert by_id["food"]["enabledForMvp"] is True
    assert by_id["medicine"]["enabledForMvp"] is True
    assert by_id["education"]["enabledForMvp"] is False
    assert by_id["housing"]["enabledForMvp"] is False
    assert by_id["pensions"]["enabledForMvp"] is False


def test_public_schemes_distinguish_verified_from_demo_without_login(app, client, fake_db):
    with app.app_context():
        seed_demo_catalogue(fake_db)
        SchemesRepository(fake_db).upsert_scheme(
            "verified-scheme-sample",
            {
                "name": {"en": "Verified Sample Scheme", "kn": "ದೃಢೀಕೃತ ಮಾದರಿ ಯೋಜನೆ"},
                "department": {"en": "Government Dept", "kn": "ಸರ್ಕಾರಿ ಇಲಾಖೆ"},
                "category": "food",
                "description": {"en": "Verified description", "kn": "ವಿವರ"},
                "authoritativeCriteriaText": "Official criteria text.",
                "eligibilityRules": [],
                "officialUrl": "https://example.gov.in/verified",
                "sourceTitle": "Official Portal",
                "lastVerifiedAt": datetime(2026, 12, 1, tzinfo=timezone.utc),
                "verificationStatus": "verified",
                "active": True,
                "coverage": "state",
                "districts": ["Mysuru", "ALL"],
                "isDemo": False,
            },
        )

    # Default includeDemo=false shows ONLY verified official schemes
    verified_res = client.get("/api/v1/schemes")
    assert verified_res.status_code == 200
    verified_items = verified_res.get_json()["data"]
    assert [s["id"] for s in verified_items] == [deterministic_scheme_uuid("verified-scheme-sample")]
    assert verified_items[0]["isDemo"] is False
    assert verified_items[0]["verificationStatus"] == "verified"

    # includeDemo=true includes demo schemes with explicit isDemo=true and non-verified status
    all_res = client.get("/api/v1/schemes?includeDemo=true&category=food")
    assert all_res.status_code == 200
    all_items = all_res.get_json()["data"]
    assert len(all_items) == 3
    demo_items = [s for s in all_items if s["isDemo"]]
    assert len(demo_items) == 2
    assert all(s["verificationStatus"] != "verified" for s in demo_items)

    # Detail route works publicly by slug or UUID without auth
    detail_res = client.get("/api/v1/schemes/demo-scheme-food-ration")
    assert detail_res.status_code == 200
    assert detail_res.get_json()["data"]["isDemo"] is True


def test_public_providers_and_filters_without_login(app, client, fake_db):
    with app.app_context():
        seed_demo_catalogue(fake_db)

    # Default verified-only returns 0 because demo providers are never marked verified
    verified_only = client.get("/api/v1/providers?district=Mysuru")
    assert verified_only.status_code == 200
    assert verified_only.get_json()["data"] == []

    # includeDemo=true filters by category and locality
    demo_res = client.get(
        "/api/v1/providers?includeDemo=true&category=medicine&locality=Kuvempunagar"
    )
    assert demo_res.status_code == 200
    providers = demo_res.get_json()["data"]
    assert len(providers) == 1
    assert providers[0]["id"] == deterministic_provider_uuid("demo-provider-med-kuvempu")
    assert providers[0]["isDemo"] is True
    assert providers[0]["verificationStatus"] != "verified"


def test_public_filters_cover_food_medicine_welfare_and_community_orgs(app, client, fake_db):
    with app.app_context():
        seed_real_catalogue(fake_db)

    food_centers = client.get("/api/v1/providers?serviceType=food_center&limit=50").get_json()["data"]
    med_services = client.get("/api/v1/providers?serviceType=medicine_service&limit=50").get_json()["data"]
    community_orgs = client.get("/api/v1/providers?serviceType=community_org&limit=50").get_json()["data"]
    gov_schemes = client.get("/api/v1/schemes?schemeType=government_welfare&limit=50").get_json()["data"]
    ngo_schemes = client.get("/api/v1/schemes?schemeType=community_support&limit=50").get_json()["data"]

    assert len(food_centers) >= 4
    assert all(p["serviceType"] == "food_center" for p in food_centers)
    assert len(med_services) >= 6
    assert all(p["serviceType"] == "medicine_service" for p in med_services)
    assert len(community_orgs) >= 4
    assert all(p["serviceType"] == "community_org" for p in community_orgs)
    assert len(gov_schemes) >= 6
    assert all(s["schemeType"] == "government_welfare" for s in gov_schemes)
    assert len(ngo_schemes) >= 2
    assert all(s["schemeType"] == "community_support" for s in ngo_schemes)


def test_validation_blocks_demo_marked_as_verified_and_rejects_diagnosis_fields():
    with pytest.raises(ValidationError):
        validate_scheme_record(
            {
                "name": "Bad Demo",
                "department": "Dept",
                "category": "food",
                "description": "Desc",
                "authoritativeCriteriaText": "Text",
                "eligibilityRules": [],
                "officialUrl": "https://example.gov.in",
                "sourceTitle": "Source",
                "verificationStatus": "verified",
                "coverage": "district",
                "isDemo": True,
                "active": True,
            }
        )

    with pytest.raises(ValidationError):
        validate_provider_record(
            {
                "name": "Fake Verified Provider",
                "address": "Mysuru",
                "categories": ["food"],
                "district": "Mysuru",
                "availabilityStatus": "available",
                "verificationStatus": "verified",
                "isDemo": True,
                "active": True,
            }
        )

    with pytest.raises(ValidationError):
        validate_need_payload(
            {
                "category": "medicine",
                "district": "Mysuru",
                "answers": {"diagnosis": "must be rejected"},
            }
        )


def test_consent_referral_and_confirmation_repositories(app, fake_db):
    with app.app_context():
        consent_repo = ConsentsRepository(fake_db)
        consent = consent_repo.create_consent(
            {
                "userId": CITIZEN_1_ID,
                "needId": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1",
                "providerId": PROVIDER_FOOD_ORG_ID,
                "purpose": "Food referral",
                "sharedFields": ["category", "locality"],
                "recordedBy": CITIZEN_1_ID,
            }
        )
        assert consent["status"] == "granted"
        withdrawn = consent_repo.withdraw_consent(consent["id"])
        assert withdrawn["status"] == "withdrawn"

        ref_repo = ReferralsRepository(fake_db)
        ref = ref_repo.create_referral(
            {
                "userId": CITIZEN_1_ID,
                "needId": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1",
                "providerId": PROVIDER_FOOD_ORG_ID,
                "consentId": consent["id"],
                "category": "food",
                "idempotencyKey": "idem-repo-1",
                "createdBy": CITIZEN_1_ID,
            },
            actor_id=CITIZEN_1_ID,
            actor_role="citizen",
        )
        assert ref_repo.get_by_idempotency_key(CITIZEN_1_ID, "idem-repo-1")["id"] == ref["id"]

        # Invalid direct jump SENT -> COMPLETED must fail
        with pytest.raises(ConflictError):
            ref_repo.transition_status(ref["id"], "COMPLETED", PROVIDER_FOOD_ORG_ID, "provider")

        ref_repo.transition_status(ref["id"], "ACCEPTED", PROVIDER_FOOD_ORG_ID, "provider")
        ref_repo.transition_status(ref["id"], "DELIVERED_PENDING_CONFIRMATION", PROVIDER_FOOD_ORG_ID, "provider")

        events, _ = ReferralEventsRepository(fake_db).list_for_referral(ref["id"])
        assert [e["eventType"] for e in events] == ["SENT", "ACCEPTED", "DELIVERED_PENDING_CONFIRMATION"]

        conf_repo = ConfirmationsRepository(fake_db)
        conf_repo.record_confirmation(ref["id"], PROVIDER_FOOD_ORG_ID, "provider_delivery")
        conf_repo.record_confirmation(ref["id"], CITIZEN_1_ID, "recipient_received")
        assert len(conf_repo.list_for_referral(ref["id"])) == 2
