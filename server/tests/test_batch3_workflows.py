"""Tests for Needs, Scheme Matching, Providers, Consents, and Referrals (Supabase backend)."""

from datetime import datetime, timezone

from app.repositories.providers_repo import deterministic_provider_uuid
from app.repositories.schemes_repo import SchemesRepository, deterministic_scheme_uuid
from app.repositories.users_repo import UsersRepository
from scripts.seed_demo import seed_demo_catalogue
from tests.conftest import (
    CITIZEN_1_ID,
    PROVIDER_FOOD_ORG_ID,
    WORKER_1_ID,
    auth_header,
)


def test_needs_assessment_validation_ownership_and_worker_assisted(app, client, fake_db):
    with app.app_context():
        UsersRepository(fake_db).get_or_create_citizen(
            uid=CITIZEN_1_ID, email="asha@example.com", display_name="Asha Mysuru"
        )

    # Valid food assessment
    res = client.post(
        "/api/v1/needs",
        headers=auth_header("token-citizen-1"),
        json={
            "category": "food",
            "district": "Mysuru",
            "locality": "Saraswathipuram",
            "answers": {
                "ageGroup": "18_to_59",
                "rationCardType": "bpl_or_antyodaya",
                "hasStateHealthCard": "unsure",
                "urgency": "immediate",
                "foodSupportType": "dry_rations",
                "householdSize": "2_to_4",
            },
        },
    )
    assert res.status_code == 201
    need = res.get_json()["data"]
    assert need["category"] == "food"
    assert need["priority"] == "high"
    assert need["userId"] == CITIZEN_1_ID

    # Another citizen cannot read citizen-1's need
    other_read = client.get(
        f"/api/v1/needs/{need['id']}", headers=auth_header("token-citizen-2")
    )
    assert other_read.status_code == 404

    # Provider cannot submit needs
    provider_post = client.post(
        "/api/v1/needs",
        headers=auth_header("token-provider-food"),
        json={"category": "food", "district": "Mysuru", "answers": {}},
    )
    assert provider_post.status_code == 403

    # Invalid category, district, or diagnosis answer rejected
    for bad_payload in (
        {"category": "education", "district": "Mysuru", "answers": {}},
        {"category": "food", "district": "Bengaluru", "answers": {}},
        {
            "category": "medicine",
            "district": "Mysuru",
            "answers": {"diagnosis": "sensitive-should-reject"},
        },
    ):
        bad_res = client.post(
            "/api/v1/needs",
            headers=auth_header("token-citizen-1"),
            json=bad_payload,
        )
        assert bad_res.status_code == 400

    # Health worker creates assisted medicine assessment for citizen-1
    worker_res = client.post(
        "/api/v1/needs",
        headers=auth_header("token-worker-1"),
        json={
            "citizenId": CITIZEN_1_ID,
            "category": "medicine",
            "district": "Mysuru",
            "locality": "Kuvempunagar",
            "answers": {
                "ageGroup": "60_plus",
                "rationCardType": "apl",
                "hasDoctorPrescription": "yes",
                "urgency": "this_week",
            },
        },
    )
    assert worker_res.status_code == 201
    assisted_need = worker_res.get_json()["data"]
    assert assisted_need["userId"] == CITIZEN_1_ID
    assert assisted_need["createdBy"] == WORKER_1_ID
    assert WORKER_1_ID in assisted_need["assignedWorkerIds"]


def test_deterministic_scheme_matching_all_states_and_verified_separation(app, client, fake_db):
    with app.app_context():
        seed_demo_catalogue(fake_db)
        SchemesRepository(fake_db).upsert_scheme(
            "verified-food-scheme",
            {
                "name": {"en": "Verified Food Scheme", "kn": "ದೃಢೀಕೃತ ಆಹಾರ ಯೋಜನೆ"},
                "department": {"en": "Food Dept", "kn": "ಆಹಾರ ಇಲಾಖೆ"},
                "category": "food",
                "description": {"en": "Official verified scheme", "kn": "ವಿವರ"},
                "authoritativeCriteriaText": "BPL ration card required.",
                "eligibilityRules": [
                    {
                        "field": "rationCardType",
                        "op": "in",
                        "value": ["bpl_or_antyodaya"],
                        "label": {"en": "BPL ration card", "kn": "ಬಿಪಿಎಲ್ ಕಾರ್ಡ್"},
                    }
                ],
                "officialUrl": "https://example.gov.in/verified-food",
                "sourceTitle": "Official Portal",
                "lastVerifiedAt": datetime(2026, 12, 1, tzinfo=timezone.utc),
                "verificationStatus": "verified",
                "active": True,
                "coverage": "state",
                "districts": ["Mysuru", "ALL"],
                "isDemo": False,
            },
        )

    verified_id = deterministic_scheme_uuid("verified-food-scheme")
    demo_ration_id = deterministic_scheme_uuid("demo-scheme-food-ration")
    demo_meals_id = deterministic_scheme_uuid("demo-scheme-food-meals")

    # Eligible for verified + ration demo, ineligible for cooked meals demo
    eligible_res = client.post(
        "/api/v1/schemes/match",
        headers=auth_header("token-citizen-1"),
        json={
            "category": "food",
            "district": "Mysuru",
            "includeDemo": True,
            "answers": {
                "rationCardType": "bpl_or_antyodaya",
                "foodSupportType": "dry_rations",
            },
        },
    )
    assert eligible_res.status_code == 200
    by_id = {r["schemeId"]: r for r in eligible_res.get_json()["data"]["results"]}
    assert by_id[verified_id]["matchStatus"] == "POTENTIAL_MATCH"
    assert by_id[verified_id]["isDemo"] is False
    assert by_id[demo_ration_id]["matchStatus"] == "POTENTIAL_MATCH"
    assert by_id[demo_ration_id]["isDemo"] is True
    assert by_id[demo_meals_id]["matchStatus"] == "CRITERIA_NOT_MET"
    assert len(by_id[demo_meals_id]["unmetCriteria"]) == 1

    # Unsure answer -> INSUFFICIENT_INFORMATION (and includeDemo=false hides demo schemes)
    unsure_res = client.post(
        "/api/v1/schemes/match",
        headers=auth_header("token-citizen-1"),
        json={
            "category": "food",
            "district": "Mysuru",
            "includeDemo": False,
            "answers": {"rationCardType": "unsure"},
        },
    )
    assert unsure_res.status_code == 200
    results = unsure_res.get_json()["data"]["results"]
    assert [r["schemeId"] for r in results] == [verified_id]
    assert results[0]["matchStatus"] == "INSUFFICIENT_INFORMATION"
    assert len(results[0]["unknownCriteria"]) == 1


def test_provider_search_and_approximate_distance_with_missing_coords_fallback(app, client, fake_db):
    with app.app_context():
        seed_demo_catalogue(fake_db)

    # Search by query text and locality reference for approximate distance
    res = client.get(
        "/api/v1/providers?includeDemo=true&locality=Saraswathipuram&q=Annapoorna"
    )
    assert res.status_code == 200
    items = res.get_json()["data"]
    assert len(items) == 1
    assert items[0]["id"] == PROVIDER_FOOD_ORG_ID
    assert items[0]["distanceKm"] == 0.0
    assert items[0]["distanceIsApproximate"] is True

    # Provider without coordinates retains list entry with distanceKm=None
    gokulam_res = client.get(
        "/api/v1/providers?includeDemo=true&locality=Gokulam"
    )
    assert gokulam_res.status_code == 200
    gokulam_items = gokulam_res.get_json()["data"]
    assert len(gokulam_items) == 1
    assert gokulam_items[0]["id"] == deterministic_provider_uuid("demo-provider-nocords-gokulam")
    assert gokulam_items[0]["distanceKm"] is None
    assert gokulam_items[0]["distanceIsApproximate"] is False

    # refLocality computes distance without filtering out facilities in nearby localities
    nearby_res = client.get(
        "/api/v1/providers?includeDemo=true&category=medicine&refLocality=Saraswathipuram"
    )
    assert nearby_res.status_code == 200
    nearby_items = nearby_res.get_json()["data"]
    assert len(nearby_items) >= 2
    assert any(p["locality"] != "Saraswathipuram" and p["distanceIsApproximate"] for p in nearby_items)


def test_consent_and_closed_loop_referral_workflow_with_isolation(app, client, fake_db):
    with app.app_context():
        seed_demo_catalogue(fake_db)
        UsersRepository(fake_db).get_or_create_citizen(
            uid=CITIZEN_1_ID, email="asha@example.com", display_name="Asha Mysuru"
        )

    # Health worker creates assisted need so both citizen-1 and worker-1 can follow up
    need_res = client.post(
        "/api/v1/needs",
        headers=auth_header("token-worker-1"),
        json={
            "citizenId": CITIZEN_1_ID,
            "category": "food",
            "district": "Mysuru",
            "locality": "Saraswathipuram",
            "answers": {"urgency": "immediate", "foodSupportType": "cooked_meals"},
        },
    )
    assert need_res.status_code == 201
    need_id = need_res.get_json()["data"]["id"]

    # Consent rejects disallowed fields
    bad_consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "purpose": "Food help",
            "sharedFields": ["answers"],
        },
    )
    assert bad_consent.status_code == 400

    # Grant consent and withdraw it -> referral must be blocked
    withdrawn_consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "purpose": "Food help",
            "sharedFields": ["category", "locality"],
        },
    ).get_json()["data"]
    client.post(
        f"/api/v1/consents/{withdrawn_consent['id']}/withdraw",
        headers=auth_header("token-citizen-1"),
    )
    blocked_ref = client.post(
        "/api/v1/referrals",
        headers={**auth_header("token-citizen-1"), "Idempotency-Key": "idem-blocked"},
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "consentId": withdrawn_consent["id"],
        },
    )
    assert blocked_ref.status_code == 403

    # Grant active consent for Saraswathipuram provider
    consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "purpose": "Request food assistance referral",
            "sharedFields": ["category", "locality", "urgency"],
        },
    ).get_json()["data"]

    # Missing Idempotency-Key fails
    no_idem = client.post(
        "/api/v1/referrals",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "consentId": consent["id"],
        },
    )
    assert no_idem.status_code == 400

    # Create referral with Idempotency-Key
    create_headers = {**auth_header("token-citizen-1"), "Idempotency-Key": "idem-flow-1"}
    ref_res = client.post(
        "/api/v1/referrals",
        headers=create_headers,
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "consentId": consent["id"],
        },
    )
    assert ref_res.status_code == 201
    referral = ref_res.get_json()["data"]
    assert referral["status"] == "SENT"

    # Retrying same Idempotency-Key returns same referral (200, no duplicate)
    retry_res = client.post(
        "/api/v1/referrals",
        headers=create_headers,
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "consentId": consent["id"],
        },
    )
    assert retry_res.status_code == 200
    assert retry_res.get_json()["data"]["id"] == referral["id"]

    # Unrelated provider B cannot view or accept Provider A's referral
    assert (
        client.get(
            f"/api/v1/referrals/{referral['id']}",
            headers=auth_header("token-provider-med"),
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/referrals/{referral['id']}/accept",
            headers=auth_header("token-provider-med"),
        ).status_code
        == 403
    )

    # Provider A views only minimum necessary sharedSummary (no raw answers or email)
    p_detail = client.get(
        f"/api/v1/referrals/{referral['id']}",
        headers=auth_header("token-provider-food"),
    ).get_json()["data"]
    assert "idempotencyKey" not in p_detail
    assert set(p_detail["sharedSummary"].keys()) == {"category", "locality", "urgency"}

    # Cannot mark delivered before accepting, and citizen cannot confirm before delivery
    assert (
        client.post(
            f"/api/v1/referrals/{referral['id']}/mark-delivered",
            headers=auth_header("token-provider-food"),
        ).status_code
        == 409
    )
    assert (
        client.post(
            f"/api/v1/referrals/{referral['id']}/confirm-received",
            headers=auth_header("token-citizen-1"),
        ).status_code
        == 409
    )

    # Provider A accepts -> marks delivered (pending confirmation, NOT completed)
    acc = client.post(
        f"/api/v1/referrals/{referral['id']}/accept",
        headers=auth_header("token-provider-food"),
    )
    assert acc.status_code == 200
    assert acc.get_json()["data"]["status"] == "ACCEPTED"

    deliv = client.post(
        f"/api/v1/referrals/{referral['id']}/mark-delivered",
        headers=auth_header("token-provider-food"),
    )
    assert deliv.status_code == 200
    assert deliv.get_json()["data"]["status"] == "DELIVERED_PENDING_CONFIRMATION"

    # Assigned health worker confirms receipt -> transitions to COMPLETED with both confirmations
    comp = client.post(
        f"/api/v1/referrals/{referral['id']}/confirm-received",
        headers=auth_header("token-worker-1"),
    )
    assert comp.status_code == 200
    assert comp.get_json()["data"]["status"] == "COMPLETED"

    # Check full event history and dual confirmations
    final_detail = client.get(
        f"/api/v1/referrals/{referral['id']}",
        headers=auth_header("token-citizen-1"),
    ).get_json()["data"]
    assert [e["eventType"] for e in final_detail["events"]] == [
        "SENT",
        "ACCEPTED",
        "DELIVERED_PENDING_CONFIRMATION",
        "COMPLETED",
    ]
    assert {c["confirmationType"] for c in final_detail["confirmations"]} == {
        "provider_delivery",
        "recipient_received",
    }
