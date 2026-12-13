"""Phase 9 QA: full citizen-to-completion journey, security/privacy invariants, and env template checks."""

from pathlib import Path

from app.repositories.providers_repo import deterministic_provider_uuid
from app.repositories.users_repo import UsersRepository
from scripts.seed_demo import seed_demo_catalogue
from tests.conftest import (
    ADMIN_1_ID,
    CITIZEN_1_ID,
    CITIZEN_2_ID,
    PROVIDER_FOOD_ORG_ID,
    PROVIDER_MED_ORG_ID,
    auth_header,
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_full_citizen_to_completion_and_decline_recovery_journey(app, client, fake_db, monkeypatch):
    """Exercise the complete MVP critical demo path from login to referral completion."""
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    with app.app_context():
        seed_demo_catalogue(fake_db)
        UsersRepository(fake_db).get_or_create_citizen(
            uid=CITIZEN_1_ID, email="asha@example.com", display_name="Asha Mysuru"
        )
        UsersRepository(fake_db).get_or_create_citizen(
            uid=ADMIN_1_ID,
            email="admin@example.com",
            display_name="Admin User",
            trusted_role="admin",
        )

    # 1. Public catalog check before login: demo items clearly separated from verified items
    public_schemes = client.get("/api/v1/schemes?includeDemo=true").get_json()["data"]
    assert len(public_schemes) >= 2
    for scheme in public_schemes:
        assert not (scheme.get("isDemo") and scheme.get("verificationStatus") == "verified")

    public_providers = client.get("/api/v1/providers?includeDemo=true&category=food").get_json()["data"]
    assert any(p["id"] == PROVIDER_FOOD_ORG_ID for p in public_providers)
    for prov in public_providers:
        assert not (prov.get("isDemo") and prov.get("verificationStatus") == "verified")

    # 2. Citizen authenticates, views profile, and submits a food need in Saraswathipuram
    me_res = client.get("/api/v1/me", headers=auth_header("token-citizen-1"))
    assert me_res.status_code == 200
    assert me_res.get_json()["data"]["role"] == "citizen"

    need_res = client.post(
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
                "foodSupportType": "cooked_meals",
                "householdSize": "2_to_4",
            },
        },
    )
    assert need_res.status_code == 201
    need_id = need_res.get_json()["data"]["id"]

    # 3. Deterministic rule-based scheme matching (not LLM) + bounded bilingual explanation
    match_res = client.post(
        "/api/v1/schemes/match",
        headers=auth_header("token-citizen-1"),
        json={"needId": need_id, "includeDemo": True},
    )
    assert match_res.status_code == 200
    results = match_res.get_json()["data"]["results"]
    assert any(r["matchStatus"] == "POTENTIAL_MATCH" for r in results)

    explain_kn = client.post(
        "/api/v1/assistant/explain",
        headers=auth_header("token-citizen-1"),
        json={"language": "kn", "contextIds": [results[0]["schemeId"]]},
    )
    assert explain_kn.status_code == 200
    assert explain_kn.get_json()["data"]["mode"] == "fallback"

    # 4. Citizen grants explicit consent -> creates referral -> provider accepts -> marks delivered -> citizen confirms
    consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "purpose": "Connect with Mysuru meal centre",
            "sharedFields": ["category", "locality", "urgency"],
        },
    ).get_json()["data"]

    ref_res = client.post(
        "/api/v1/referrals",
        headers={**auth_header("token-citizen-1"), "Idempotency-Key": "qa-e2e-food-1"},
        json={
            "needId": need_id,
            "providerId": PROVIDER_FOOD_ORG_ID,
            "consentId": consent["id"],
        },
    )
    assert ref_res.status_code == 201
    referral_id = ref_res.get_json()["data"]["id"]

    # Citizen cannot read another user's private need or referral
    assert (
        client.get(f"/api/v1/needs/{need_id}", headers=auth_header("token-citizen-2")).status_code
        == 404
    )
    assert (
        client.get(
            f"/api/v1/referrals/{referral_id}", headers=auth_header("token-citizen-2")
        ).status_code
        == 404
    )

    assert (
        client.post(
            f"/api/v1/referrals/{referral_id}/accept",
            headers=auth_header("token-provider-food"),
        ).status_code
        == 200
    )

    delivered = client.post(
        f"/api/v1/referrals/{referral_id}/mark-delivered",
        headers=auth_header("token-provider-food"),
    )
    assert delivered.status_code == 200
    assert delivered.get_json()["data"]["status"] == "DELIVERED_PENDING_CONFIRMATION"

    completed = client.post(
        f"/api/v1/referrals/{referral_id}/confirm-received",
        headers=auth_header("token-citizen-1"),
    )
    assert completed.status_code == 200
    assert completed.get_json()["data"]["status"] == "COMPLETED"

    detail_res = client.get(
        f"/api/v1/referrals/{referral_id}",
        headers=auth_header("token-citizen-1"),
    )
    assert detail_res.status_code == 200
    completed_ref = detail_res.get_json()["data"]
    assert completed_ref["status"] == "COMPLETED"
    event_types = [e["eventType"] for e in completed_ref["events"]]
    assert event_types == ["SENT", "ACCEPTED", "DELIVERED_PENDING_CONFIRMATION", "COMPLETED"]

    # 5. Alternative provider recovery after decline on medicine need
    med_need_res = client.post(
        "/api/v1/needs",
        headers=auth_header("token-citizen-1"),
        json={
            "category": "medicine",
            "district": "Mysuru",
            "locality": "Kuvempunagar",
            "answers": {
                "ageGroup": "60_plus",
                "rationCardType": "apl",
                "hasStateHealthCard": "yes",
                "urgency": "this_week",
                "medicineSupportType": "generic_medicine_access",
                "hasDoctorPrescription": "yes",
            },
        },
    )
    assert med_need_res.status_code == 201
    med_need = med_need_res.get_json()["data"]

    med_consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": med_need["id"],
            "providerId": PROVIDER_MED_ORG_ID,
            "purpose": "Medicine assistance",
            "sharedFields": ["category", "locality"],
        },
    ).get_json()["data"]

    med_ref = client.post(
        "/api/v1/referrals",
        headers={**auth_header("token-citizen-1"), "Idempotency-Key": "qa-e2e-med-1"},
        json={
            "needId": med_need["id"],
            "providerId": PROVIDER_MED_ORG_ID,
            "consentId": med_consent["id"],
        },
    ).get_json()["data"]

    declined = client.post(
        f"/api/v1/referrals/{med_ref['id']}/decline",
        headers=auth_header("token-provider-med"),
        json={"reason": "Out of stock today"},
    )
    assert declined.status_code == 200
    assert declined.get_json()["data"]["status"] == "DECLINED"

    # Public fallback lookup finds another medicine provider in Mysuru
    alt_providers = client.get("/api/v1/providers?includeDemo=true&category=medicine").get_json()["data"]
    assert any(
        p["id"] == deterministic_provider_uuid("demo-provider-nocords-gokulam")
        for p in alt_providers
    )

    # Admin overview reflects completed referral and active records
    overview = client.get("/api/v1/admin/overview", headers=auth_header("token-admin-1")).get_json()["data"]
    assert overview["counts"]["completedReferrals"] >= 1


def test_qa_env_examples_and_gitignore_protect_secrets():
    """Verify .env.example templates and .gitignore keep secrets safe for deployment."""
    gitignore_text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gitignore_text
    assert "!.env.example" in gitignore_text

    server_example = (REPO_ROOT / "server" / ".env.example").read_text(encoding="utf-8")
    for key in ("SUPABASE_URL=", "SUPABASE_SERVICE_ROLE_KEY=", "SUPABASE_JWT_SECRET=", "CORS_ORIGINS="):
        assert key in server_example
    assert "sb_secret_" not in server_example

    client_example = (REPO_ROOT / "client" / ".env.example").read_text(encoding="utf-8")
    for key in ("VITE_API_BASE_URL=", "VITE_SUPABASE_URL=", "VITE_SUPABASE_ANON_KEY="):
        assert key in client_example
    non_comment_lines = [
        line.strip()
        for line in client_example.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    for line in non_comment_lines:
        assert "SERVICE_ROLE" not in line
        assert "JWT_SECRET" not in line
        assert "sb_secret_" not in line
