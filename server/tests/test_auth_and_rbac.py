"""Tests for Authentication, RBAC, profile protection, and role isolation."""

from app.repositories.needs_repo import NeedsRepository
from app.repositories.referrals_repo import ReferralsRepository
from app.repositories.users_repo import UsersRepository
from tests.conftest import (
    CITIZEN_1_ID,
    CITIZEN_2_ID,
    DISABLED_1_ID,
    PROVIDER_FOOD_ORG_ID,
    PROVIDER_MED_ORG_ID,
    WORKER_1_ID,
    auth_header,
)


def test_protected_endpoints_reject_missing_and_invalid_tokens(client):
    for path in ("/api/v1/me", "/api/v1/needs", "/api/v1/referrals", "/api/v1/admin/overview"):
        res_missing = client.get(path)
        assert res_missing.status_code == 401
        assert res_missing.get_json()["error"]["code"] == "UNAUTHORIZED"

        res_invalid = client.get(path, headers=auth_header("bad-token"))
        assert res_invalid.status_code == 401


def test_first_login_bootstraps_citizen_only_even_if_client_tries_role_escalation(client):
    res = client.get("/api/v1/me", headers=auth_header("token-citizen-1"))
    assert res.status_code == 200
    profile = res.get_json()["data"]
    assert profile["uid"] == CITIZEN_1_ID
    assert profile["role"] == "citizen"
    assert profile["district"] == "Mysuru"
    assert profile["preferredLanguage"] == "en"

    # Attempt to escalate role via PATCH /me must be rejected
    escalate = client.patch(
        "/api/v1/me",
        headers=auth_header("token-citizen-1"),
        json={"role": "admin"},
    )
    assert escalate.status_code == 400
    assert escalate.get_json()["error"]["code"] == "VALIDATION_ERROR"

    # Valid preference update succeeds
    updated = client.patch(
        "/api/v1/me",
        headers=auth_header("token-citizen-1"),
        json={
            "displayName": "Asha K",
            "preferredLanguage": "kn",
            "locality": "Saraswathipuram",
        },
    )
    assert updated.status_code == 200
    body = updated.get_json()["data"]
    assert body["displayName"] == "Asha K"
    assert body["preferredLanguage"] == "kn"
    assert body["locality"] == "Saraswathipuram"
    assert body["role"] == "citizen"


def test_registration_metadata_persists_valid_settings_only(app, fake_db):
    with app.app_context():
        user = UsersRepository(fake_db).get_or_create_citizen(
            uid="11111111-1111-4111-8111-111111111199",
            email="newcitizen@example.com",
            display_name="Kavya Mysuru",
            preferred_language="kn",
            locality="Kuvempunagar",
        )
        assert user["role"] == "citizen"
        assert user["preferredLanguage"] == "kn"
        assert user["locality"] == "Kuvempunagar"


def test_public_register_endpoint_saves_settings_without_role_escalation(app, client, fake_db):
    app.config["AUTH_ADMIN_CREATOR"] = lambda **kwargs: "11111111-1111-4111-8111-111111111888"

    # Client cannot escalate role or send invalid locality/password
    bad_role = client.post(
        "/api/v1/auth/register",
        json={
            "email": "escalate@example.com",
            "password": "password123",
            "displayName": "Bad Role",
            "role": "admin",
        },
    )
    assert bad_role.status_code == 400

    res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "citizen.reg@example.com",
            "password": "password123",
            "displayName": "Deepak Mysuru",
            "preferredLanguage": "kn",
            "locality": "Vijayanagar",
        },
    )
    assert res.status_code == 201
    created = res.get_json()["data"]
    assert created["email"] == "citizen.reg@example.com"
    assert created["displayName"] == "Deepak Mysuru"
    assert created["preferredLanguage"] == "kn"
    assert created["locality"] == "Vijayanagar"
    assert created["role"] == "citizen"


def test_disabled_user_is_blocked(app, client, fake_db):
    with app.app_context():
        UsersRepository(fake_db).create(
            {
                "displayName": "Disabled",
                "email": "disabled@example.com",
                "role": "citizen",
                "preferredLanguage": "en",
                "district": "Mysuru",
                "status": "disabled",
            },
            row_id=DISABLED_1_ID,
        )

    res = client.get("/api/v1/me", headers=auth_header("token-disabled"))
    assert res.status_code == 403
    assert res.get_json()["error"]["code"] == "FORBIDDEN"


def test_role_based_access_and_data_isolation(app, client, fake_db):
    with app.app_context():
        needs_repo = NeedsRepository(fake_db)
        need_c1 = needs_repo.create_need(
            {
                "userId": CITIZEN_1_ID,
                "category": "food",
                "district": "Mysuru",
                "locality": "Saraswathipuram",
                "answers": {"urgency": "this_week"},
                "assignedWorkerIds": [WORKER_1_ID],
                "createdBy": CITIZEN_1_ID,
            },
            need_id="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1",
        )
        need_c2 = needs_repo.create_need(
            {
                "userId": CITIZEN_2_ID,
                "category": "medicine",
                "district": "Mysuru",
                "locality": "Vijayanagar",
                "answers": {"urgency": "immediate"},
                "assignedWorkerIds": [],
                "createdBy": CITIZEN_2_ID,
            },
            need_id="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2",
        )

        ref_repo = ReferralsRepository(fake_db)
        ref_repo.create_referral(
            {
                "userId": CITIZEN_1_ID,
                "needId": need_c1["id"],
                "providerId": PROVIDER_FOOD_ORG_ID,
                "consentId": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1",
                "category": "food",
                "idempotencyKey": "idem-1",
                "assignedWorkerIds": [WORKER_1_ID],
                "createdBy": CITIZEN_1_ID,
            },
            actor_id=CITIZEN_1_ID,
            actor_role="citizen",
        )
        ref_repo.create_referral(
            {
                "userId": CITIZEN_2_ID,
                "needId": need_c2["id"],
                "providerId": PROVIDER_MED_ORG_ID,
                "consentId": "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb2",
                "category": "medicine",
                "idempotencyKey": "idem-2",
                "assignedWorkerIds": [],
                "createdBy": CITIZEN_2_ID,
            },
            actor_id=CITIZEN_2_ID,
            actor_role="citizen",
        )

    # Citizen 1 sees only own needs and referrals, cannot access admin endpoint
    c1_needs = client.get("/api/v1/needs", headers=auth_header("token-citizen-1"))
    assert c1_needs.status_code == 200
    assert [n["id"] for n in c1_needs.get_json()["data"]] == [need_c1["id"]]

    c1_refs = client.get("/api/v1/referrals", headers=auth_header("token-citizen-1"))
    assert c1_refs.status_code == 200
    assert len(c1_refs.get_json()["data"]) == 1
    assert c1_refs.get_json()["data"][0]["userId"] == CITIZEN_1_ID

    assert client.get("/api/v1/admin/overview", headers=auth_header("token-citizen-1")).status_code == 403

    # Provider sees only assigned referrals and is denied raw needs & admin
    p_refs = client.get("/api/v1/referrals", headers=auth_header("token-provider-food"))
    assert p_refs.status_code == 200
    assert len(p_refs.get_json()["data"]) == 1
    assert p_refs.get_json()["data"][0]["providerId"] == PROVIDER_FOOD_ORG_ID

    assert client.get("/api/v1/needs", headers=auth_header("token-provider-food")).status_code == 403
    assert client.get("/api/v1/admin/overview", headers=auth_header("token-provider-food")).status_code == 403

    # Health worker sees only assigned cases
    w_needs = client.get("/api/v1/needs", headers=auth_header("token-worker-1"))
    assert w_needs.status_code == 200
    assert [n["id"] for n in w_needs.get_json()["data"]] == [need_c1["id"]]
    assert client.get("/api/v1/admin/overview", headers=auth_header("token-worker-1")).status_code == 403

    # Admin accesses overview and full lists
    admin_res = client.get("/api/v1/admin/overview", headers=auth_header("token-admin-1"))
    assert admin_res.status_code == 200
    assert admin_res.get_json()["data"]["counts"]["referralsSampled"] == 2


def test_register_supports_citizen_or_admin_selection(app, client, fake_db):
    app.config["AUTH_ADMIN_CREATOR"] = lambda **kwargs: "11111111-1111-4111-8111-111111111777"

    # Unsupported accountType is rejected
    bad_type = client.post(
        "/api/v1/auth/register",
        json={
            "email": "badtype@example.com",
            "password": "password123",
            "displayName": "Bad Type",
            "accountType": "superuser",
        },
    )
    assert bad_type.status_code == 400

    # Valid admin accountType provisions admin account directly
    ok_admin = client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin.reg@example.com",
            "password": "password123",
            "displayName": "Admin One",
            "preferredLanguage": "en",
            "locality": "Nazarbad",
            "accountType": "admin",
        },
    )
    assert ok_admin.status_code == 201
    created = ok_admin.get_json()["data"]
    assert created["role"] == "admin"
    assert created["locality"] == "Nazarbad"
