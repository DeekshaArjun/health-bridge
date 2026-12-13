"""Tests for Phase 8 Admin operations, audit logging, and bounded AI Assistant."""

from app.repositories.providers_repo import ProvidersRepository
from app.repositories.users_repo import UsersRepository
from scripts.seed_demo import seed_demo_catalogue
from tests.conftest import ADMIN_1_ID, CITIZEN_1_ID, auth_header


def _seed_admin_and_catalogue(app, fake_db):
    with app.app_context():
        UsersRepository(fake_db).get_or_create_citizen(
            uid=ADMIN_1_ID,
            email="admin@example.com",
            display_name="Admin User",
            trusted_role="admin",
        )
        UsersRepository(fake_db).get_or_create_citizen(
            uid=CITIZEN_1_ID,
            email="asha@example.com",
            display_name="Asha Mysuru",
        )
        seed_demo_catalogue(fake_db)


def test_admin_endpoints_reject_non_admin_users(app, client, fake_db):
    _seed_admin_and_catalogue(app, fake_db)

    protected_routes = [
        ("GET", "/api/v1/admin/overview", None),
        ("GET", "/api/v1/admin/schemes", None),
        ("POST", "/api/v1/admin/schemes", {"name": "Test"}),
        ("GET", "/api/v1/admin/providers", None),
        ("POST", "/api/v1/admin/providers", {"name": "Test"}),
        ("GET", "/api/v1/admin/referrals", None),
        ("GET", "/api/v1/admin/audit-logs", None),
    ]

    for method, path, body in protected_routes:
        unauth_res = client.open(path, method=method, json=body)
        assert unauth_res.status_code == 401

        for token in ("token-citizen-1", "token-provider-food", "token-worker-1"):
            res = client.open(path, method=method, headers=auth_header(token), json=body)
            assert res.status_code == 403


def test_admin_overview_and_scheme_crud_validation_and_audit(app, client, fake_db):
    _seed_admin_and_catalogue(app, fake_db)

    # Admin overview returns non-empty summary counts
    overview_res = client.get("/api/v1/admin/overview", headers=auth_header("token-admin-1"))
    assert overview_res.status_code == 200
    counts = overview_res.get_json()["data"]["counts"]
    assert counts["totalSchemes"] >= 2
    assert counts["totalProviders"] >= 2

    # Demo schemes must NEVER be created as officially verified
    bad_scheme_res = client.post(
        "/api/v1/admin/schemes",
        headers=auth_header("token-admin-1"),
        json={
            "name": {"en": "Invalid Demo Verified Scheme", "kn": "ಅಮಾನ್ಯ ಯೋಜನೆ"},
            "department": {"en": "Health Dept", "kn": "ಆರೋಗ್ಯ ಇಲಾಖೆ"},
            "category": "medicine",
            "description": {"en": "Sample description", "kn": "ವಿವರಣೆ"},
            "authoritativeCriteriaText": "Sample rule text",
            "officialUrl": "https://karunadu.karnataka.gov.in",
            "sourceTitle": "Demo Portal",
            "verificationStatus": "verified",
            "coverage": "district",
            "isDemo": True,
            "active": True,
        },
    )
    assert bad_scheme_res.status_code == 400

    # Valid unverified demo scheme creation succeeds
    create_res = client.post(
        "/api/v1/admin/schemes",
        headers=auth_header("token-admin-1"),
        json={
            "name": {"en": "Mysuru Nutrition Support", "kn": "ಮೈಸೂರು ಪೋಷಣಾ ಸಹಾಯ"},
            "department": {"en": "Food & Civil Supplies", "kn": "ಆಹಾರ ಇಲಾಖೆ"},
            "category": "food",
            "description": {"en": "District food scheme entry.", "kn": "ಜಿಲ್ಲಾ ಆಹಾರ ಯೋಜನೆ."},
            "authoritativeCriteriaText": "BPL card holders in Mysuru district.",
            "officialUrl": "https://ahara.karnataka.gov.in",
            "sourceTitle": "Ahara Karnataka",
            "verificationStatus": "needs_review",
            "coverage": "district",
            "isDemo": True,
            "active": True,
        },
    )
    assert create_res.status_code == 201
    created = create_res.get_json()["data"]
    assert created["verificationStatus"] == "needs_review"
    assert created["isDemo"] is True

    # Filter schemes in admin list
    filtered_res = client.get(
        "/api/v1/admin/schemes?q=Nutrition&category=food",
        headers=auth_header("token-admin-1"),
    )
    assert filtered_res.status_code == 200
    assert any(s["id"] == created["id"] for s in filtered_res.get_json()["data"])

    # Deactivate scheme via PATCH -> hidden from public listing, visible to admin
    patch_res = client.patch(
        f"/api/v1/admin/schemes/{created['id']}",
        headers=auth_header("token-admin-1"),
        json={"active": False},
    )
    assert patch_res.status_code == 200
    assert patch_res.get_json()["data"]["active"] is False

    public_schemes = client.get("/api/v1/schemes").get_json()["data"]
    assert all(s["id"] != created["id"] for s in public_schemes)

    inactive_admin_schemes = client.get(
        "/api/v1/admin/schemes?active=false",
        headers=auth_header("token-admin-1"),
    ).get_json()["data"]
    assert any(s["id"] == created["id"] for s in inactive_admin_schemes)

    # Audit logs recorded create and update/deactivate actions
    logs_res = client.get("/api/v1/admin/audit-logs", headers=auth_header("token-admin-1"))
    assert logs_res.status_code == 200
    actions = [entry["action"] for entry in logs_res.get_json()["data"]]
    assert "scheme.create" in actions
    assert any(a in ("scheme.deactivate", "scheme.update") for a in actions)


def test_admin_provider_crud_verification_and_referrals_oversight(app, client, fake_db):
    _seed_admin_and_catalogue(app, fake_db)

    # Reject unknown locality or demo+verified combination
    bad_prov = client.post(
        "/api/v1/admin/providers",
        headers=auth_header("token-admin-1"),
        json={
            "name": {"en": "Bad Locality Clinic", "kn": "ಕ್ಲಿನಿಕ್"},
            "categories": ["medicine"],
            "address": "1st Cross, Mysuru",
            "district": "Mysuru",
            "locality": "UnknownCity",
            "isDemo": True,
            "verificationStatus": "pending",
        },
    )
    assert bad_prov.status_code == 400

    # Create valid pending non-demo provider
    create_res = client.post(
        "/api/v1/admin/providers",
        headers=auth_header("token-admin-1"),
        json={
            "name": {"en": "Mysuru Community Dispensary", "kn": "ಮೈಸೂರು ಸಮುದಾಯ ಔಷಧಾಲಯ"},
            "description": {"en": "Essential medicine desk.", "kn": "ಅಗತ್ಯ ಔಷಧ ಕೇಂದ್ರ."},
            "categories": ["medicine"],
            "address": "KR Hospital Road, Mysuru",
            "district": "Mysuru",
            "locality": "Nazarbad",
            "latitude": 12.3078,
            "longitude": 76.6637,
            "contactMethod": "Desk #2 / +91-821-000000",
            "availabilityStatus": "available",
            "verificationStatus": "pending",
            "isDemo": False,
            "active": True,
        },
    )
    assert create_res.status_code == 201
    provider = create_res.get_json()["data"]
    assert provider["verificationStatus"] == "pending"

    # Admin verifies non-demo provider with evidence & note
    verify_res = client.patch(
        f"/api/v1/admin/providers/{provider['id']}",
        headers=auth_header("token-admin-1"),
        json={
            "verificationStatus": "verified",
            "verificationSource": "Mysuru DHO Registry #402",
            "verificationNote": "Confirmed operating hours with DHO.",
        },
    )
    assert verify_res.status_code == 200
    verified = verify_res.get_json()["data"]
    assert verified["verificationStatus"] == "verified"
    assert verified["verificationSource"] == "Mysuru DHO Registry #402"

    # Admin cannot mark a demo provider as verified
    demo_prov = [
        p for p in ProvidersRepository(fake_db).list_admin_providers()[0] if p.get("isDemo")
    ][0]
    bad_verify = client.patch(
        f"/api/v1/admin/providers/{demo_prov['id']}",
        headers=auth_header("token-admin-1"),
        json={"verificationStatus": "verified"},
    )
    assert bad_verify.status_code == 400

    # Admin referrals monitoring endpoint returns 200
    ref_res = client.get("/api/v1/admin/referrals", headers=auth_header("token-admin-1"))
    assert ref_res.status_code == 200
    assert isinstance(ref_res.get_json()["data"], list)

    logs = client.get("/api/v1/admin/audit-logs", headers=auth_header("token-admin-1")).get_json()["data"]
    actions = [entry["action"] for entry in logs]
    assert "provider.create" in actions
    assert "provider.verify_status" in actions


def test_admin_can_accept_and_mark_referral_delivered(app, client, fake_db):
    _seed_admin_and_catalogue(app, fake_db)
    need = client.post(
        "/api/v1/needs",
        headers=auth_header("token-citizen-1"),
        json={
            "category": "medicine",
            "district": "Mysuru",
            "locality": "Nazarbad",
            "answers": {"urgency": "immediate"},
        },
    ).get_json()["data"]

    providers = client.get("/api/v1/providers?includeDemo=true&category=medicine").get_json()["data"]
    provider_id = providers[0]["id"]

    consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need["id"],
            "providerId": provider_id,
            "purpose": "Medicine referral",
            "sharedFields": ["category", "locality"],
        },
    ).get_json()["data"]

    referral = client.post(
        "/api/v1/referrals",
        headers={**auth_header("token-citizen-1"), "Idempotency-Key": "admin-accept-test-1"},
        json={"needId": need["id"], "providerId": provider_id, "consentId": consent["id"]},
    ).get_json()["data"]
    assert referral["status"] == "SENT"

    # Admin cannot accept without verifying details as genuine
    unverified_acc = client.post(
        f"/api/v1/referrals/{referral['id']}/accept",
        headers=auth_header("token-admin-1"),
    )
    assert unverified_acc.status_code == 400

    # Admin verifies details as genuine, accepts, and marks delivered; citizen confirms receipt for COMPLETED
    acc = client.post(
        f"/api/v1/referrals/{referral['id']}/accept",
        headers=auth_header("token-admin-1"),
        json={"verifiedGenuine": True, "verificationNote": "Consent and need verified genuine."},
    )
    assert acc.status_code == 200
    assert acc.get_json()["data"]["status"] == "ACCEPTED"

    deliv = client.post(
        f"/api/v1/referrals/{referral['id']}/mark-delivered",
        headers=auth_header("token-admin-1"),
    )
    assert deliv.status_code == 200
    assert deliv.get_json()["data"]["status"] == "DELIVERED_PENDING_CONFIRMATION"

    comp = client.post(
        f"/api/v1/referrals/{referral['id']}/confirm-received",
        headers=auth_header("token-citizen-1"),
    )
    assert comp.status_code == 200
    assert comp.get_json()["data"]["status"] == "COMPLETED"


def test_admin_referral_rejection_requires_message_and_notifies_citizen(app, client, fake_db):
    _seed_admin_and_catalogue(app, fake_db)
    need = client.post(
        "/api/v1/needs",
        headers=auth_header("token-citizen-1"),
        json={
            "category": "food",
            "district": "Mysuru",
            "locality": "Saraswathipuram",
            "answers": {"urgency": "immediate"},
        },
    ).get_json()["data"]

    providers = client.get("/api/v1/providers?includeDemo=true&category=food").get_json()["data"]
    provider_id = providers[0]["id"]

    consent = client.post(
        "/api/v1/consents",
        headers=auth_header("token-citizen-1"),
        json={
            "needId": need["id"],
            "providerId": provider_id,
            "purpose": "Food support",
            "sharedFields": ["category", "locality"],
        },
    ).get_json()["data"]

    referral = client.post(
        "/api/v1/referrals",
        headers={**auth_header("token-citizen-1"), "Idempotency-Key": "admin-reject-test-1"},
        json={"needId": need["id"], "providerId": provider_id, "consentId": consent["id"]},
    ).get_json()["data"]

    # Admin list includes verificationContext for genuineness review
    admin_refs = client.get("/api/v1/admin/referrals", headers=auth_header("token-admin-1")).get_json()["data"]
    matching_ref = next(r for r in admin_refs if r["id"] == referral["id"])
    assert matching_ref["verificationContext"]["consentStatus"] == "granted"

    # Admin rejection without message must fail
    no_reason = client.post(
        f"/api/v1/referrals/{referral['id']}/decline",
        headers=auth_header("token-admin-1"),
        json={"reason": "   "},
    )
    assert no_reason.status_code == 400

    # Admin rejection with message succeeds and citizen sees exact message
    msg = "Locality mismatch with supporting documentation; please update locality and resubmit."
    declined = client.post(
        f"/api/v1/referrals/{referral['id']}/decline",
        headers=auth_header("token-admin-1"),
        json={"reason": msg},
    )
    assert declined.status_code == 200
    assert declined.get_json()["data"]["status"] == "DECLINED"
    assert declined.get_json()["data"]["rejectionReason"] == msg

    citizen_detail = client.get(
        f"/api/v1/referrals/{referral['id']}",
        headers=auth_header("token-citizen-1"),
    ).get_json()["data"]
    assert citizen_detail["rejectionReason"] == msg


def test_assistant_explain_fallback_and_mocked_llm(app, client, fake_db, monkeypatch):
    _seed_admin_and_catalogue(app, fake_db)
    schemes = client.get("/api/v1/schemes?includeDemo=true").get_json()["data"]
    scheme_id = schemes[0]["id"]

    # Unauthenticated rejected
    assert client.post("/api/v1/assistant/explain", json={"contextIds": [scheme_id]}).status_code == 401

    # Validation checks
    assert (
        client.post(
            "/api/v1/assistant/explain",
            headers=auth_header("token-citizen-1"),
            json={"contextIds": []},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/v1/assistant/explain",
            headers=auth_header("token-citizen-1"),
            json={"language": "fr", "contextIds": [scheme_id]},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/v1/assistant/explain",
            headers=auth_header("token-citizen-1"),
            json={"language": "en", "contextIds": ["non-existent-id"]},
        ).status_code
        == 400
    )

    # Deterministic fallback in English and Kannada when no LLM_API_KEY is configured
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    res_en = client.post(
        "/api/v1/assistant/explain",
        headers=auth_header("token-citizen-1"),
        json={
            "language": "en",
            "question": "What documents are needed?",
            "contextIds": [scheme_id],
        },
    )
    assert res_en.status_code == 200
    data_en = res_en.get_json()["data"]
    assert data_en["mode"] == "fallback"
    assert "does not guarantee" in data_en["disclaimer"].lower()
    assert len(data_en["sources"]) >= 1

    res_kn = client.post(
        "/api/v1/assistant/explain",
        headers=auth_header("token-citizen-1"),
        json={"language": "kn", "contextIds": [scheme_id]},
    )
    assert res_kn.status_code == 200
    data_kn = res_kn.get_json()["data"]
    assert data_kn["mode"] == "fallback"
    assert data_kn["language"] == "kn"
    assert "ಮಾಹಿತಿಗಾಗಿ" in data_kn["disclaimer"]

    # Mocked LLM mode when LLM_API_KEY is set
    monkeypatch.setenv("LLM_API_KEY", "test-key-never-real")
    captured_payloads = []

    class FakeResponse:
        status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return {
                "choices": [
                    {
                        "message": {
                            "content": "Grounded explanation: Please bring basic identity documents to the official desk."
                        }
                    }
                ]
            }

    def fake_post(url, headers=None, json=None, timeout=None):
        captured_payloads.append(json)
        return FakeResponse()

    monkeypatch.setattr("app.services.assistant_service.httpx.post", fake_post)
    llm_res = client.post(
        "/api/v1/assistant/explain",
        headers=auth_header("token-citizen-1"),
        json={
            "language": "en",
            "question": "Explain steps simply",
            "contextIds": [scheme_id],
        },
    )
    assert llm_res.status_code == 200
    llm_data = llm_res.get_json()["data"]
    assert llm_data["mode"] == "llm"
    assert "Grounded explanation:" in llm_data["explanation"]
    assert len(captured_payloads) == 1
    assert "asha@example.com" not in str(captured_payloads[0])

    # Safe fallback when LLM HTTP request raises
    def failing_post(*args, **kwargs):
        raise RuntimeError("simulated timeout")

    monkeypatch.setattr("app.services.assistant_service.httpx.post", failing_post)
    timeout_res = client.post(
        "/api/v1/assistant/explain",
        headers=auth_header("token-citizen-1"),
        json={"language": "en", "contextIds": [scheme_id]},
    )
    assert timeout_res.status_code == 200
    assert timeout_res.get_json()["data"]["mode"] == "fallback"
