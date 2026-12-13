"""Tests for citizen benefit receipt confirmation and feedback on schemes and providers."""

from app.repositories.providers_repo import ProvidersRepository
from app.repositories.schemes_repo import SchemesRepository
from app.repositories.users_repo import UsersRepository
from scripts.seed_real_mysuru import seed_real_catalogue
from tests.conftest import ADMIN_1_ID, CITIZEN_1_ID, CITIZEN_2_ID, auth_header


def test_benefit_feedback_for_scheme_and_provider_and_isolation(app, client, fake_db):
    with app.app_context():
        seed_real_catalogue(fake_db)
        UsersRepository(fake_db).get_or_create_citizen(
            uid=CITIZEN_1_ID, email="asha@example.com", display_name="Asha Mysuru"
        )
        UsersRepository(fake_db).get_or_create_citizen(
            uid=CITIZEN_2_ID, email="ravi@example.com", display_name="Ravi Mysuru"
        )
        UsersRepository(fake_db).get_or_create_citizen(
            uid=ADMIN_1_ID,
            email="admin@example.com",
            display_name="Admin User",
            trusted_role="admin",
        )
        scheme = SchemesRepository(fake_db).list_admin_schemes(limit=5)[0][0]
        provider = ProvidersRepository(fake_db).list_admin_providers(limit=5)[0][0]

    # Unauthenticated blocked
    assert client.post("/api/v1/feedback", json={}).status_code == 401
    assert client.get("/api/v1/feedback").status_code == 401

    # Citizen submits feedback confirming receipt from a government scheme
    scheme_res = client.post(
        "/api/v1/feedback",
        headers=auth_header("token-citizen-1"),
        json={
            "targetType": "scheme",
            "targetId": scheme["id"],
            "outcomeStatus": "received",
            "rating": 5,
            "comment": "Received monthly ration allocation after e-KYC.",
        },
    )
    assert scheme_res.status_code == 201
    s_fb = scheme_res.get_json()["data"]
    assert s_fb["targetType"] == "scheme"
    assert s_fb["receivedBenefit"] is True
    assert s_fb["outcomeStatus"] == "received"
    assert s_fb["rating"] == 5

    # Citizen submits feedback confirming support from a Mysuru provider
    prov_res = client.post(
        "/api/v1/feedback",
        headers=auth_header("token-citizen-1"),
        json={
            "targetType": "provider",
            "targetId": provider["id"],
            "outcomeStatus": "applied_pending",
            "rating": 4,
            "comment": "Visited counter, helpful staff.",
        },
    )
    assert prov_res.status_code == 201
    p_fb = prov_res.get_json()["data"]
    assert p_fb["targetType"] == "provider"
    assert p_fb["receivedBenefit"] is False

    # Validation & missing target rejections
    assert (
        client.post(
            "/api/v1/feedback",
            headers=auth_header("token-citizen-1"),
            json={
                "targetType": "scheme",
                "targetId": "00000000-0000-0000-0000-000000000000",
                "outcomeStatus": "received",
            },
        ).status_code
        == 404
    )
    assert (
        client.post(
            "/api/v1/feedback",
            headers=auth_header("token-citizen-1"),
            json={
                "targetType": "invalid",
                "targetId": scheme["id"],
                "outcomeStatus": "received",
            },
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/v1/feedback",
            headers=auth_header("token-citizen-1"),
            json={
                "targetType": "scheme",
                "targetId": scheme["id"],
                "outcomeStatus": "received",
                "rating": 9,
            },
        ).status_code
        == 400
    )

    # Citizen 2 sees empty own feedback list (isolated from Citizen 1)
    c2_list = client.get("/api/v1/feedback", headers=auth_header("token-citizen-2"))
    assert c2_list.status_code == 200
    assert c2_list.get_json()["data"] == []

    # Citizen 1 sees both own feedback items
    c1_list = client.get("/api/v1/feedback", headers=auth_header("token-citizen-1"))
    assert len(c1_list.get_json()["data"]) == 2

    # Admin sees all feedback and filters by targetType
    admin_list = client.get(
        "/api/v1/feedback?targetType=scheme", headers=auth_header("token-admin-1")
    )
    assert admin_list.status_code == 200
    assert len(admin_list.get_json()["data"]) == 1
    assert admin_list.get_json()["data"][0]["targetType"] == "scheme"
