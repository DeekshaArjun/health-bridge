"""Pytest fixtures configuring Flask with an in-memory Supabase DB and JWT verifier."""

import pytest

from app import create_app
from app.repositories.providers_repo import deterministic_provider_uuid
from app.utils.errors import UnauthorizedError
from tests.fake_supabase import FakeSupabaseClient

CITIZEN_1_ID = "11111111-1111-4111-8111-111111111101"
CITIZEN_2_ID = "11111111-1111-4111-8111-111111111102"
PROVIDER_FOOD_USER_ID = "22222222-2222-4222-8222-222222222201"
PROVIDER_MED_USER_ID = "22222222-2222-4222-8222-222222222202"
WORKER_1_ID = "33333333-3333-4333-8333-333333333301"
ADMIN_1_ID = "44444444-4444-4444-8444-444444444401"
DISABLED_1_ID = "55555555-5555-4555-8555-555555555501"

PROVIDER_FOOD_ORG_ID = deterministic_provider_uuid("demo-provider-food-saraswathi")
PROVIDER_MED_ORG_ID = deterministic_provider_uuid("demo-provider-med-kuvempu")

TOKENS = {
    "token-citizen-1": {
        "sub": CITIZEN_1_ID,
        "email": "asha@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Asha Mysuru"},
        "app_metadata": {},
    },
    "token-citizen-2": {
        "sub": CITIZEN_2_ID,
        "email": "ravi@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Ravi Mysuru"},
        "app_metadata": {},
    },
    "token-provider-food": {
        "sub": PROVIDER_FOOD_USER_ID,
        "email": "food@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Food Provider Staff"},
        "app_metadata": {
            "role": "provider",
            "provider_id": PROVIDER_FOOD_ORG_ID,
        },
    },
    "token-provider-med": {
        "sub": PROVIDER_MED_USER_ID,
        "email": "med@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Med Provider Staff"},
        "app_metadata": {
            "role": "provider",
            "provider_id": PROVIDER_MED_ORG_ID,
        },
    },
    "token-worker-1": {
        "sub": WORKER_1_ID,
        "email": "worker@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Meena Health Worker"},
        "app_metadata": {"role": "health_worker"},
    },
    "token-admin-1": {
        "sub": ADMIN_1_ID,
        "email": "admin@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Admin User"},
        "app_metadata": {"role": "admin"},
    },
    "token-disabled": {
        "sub": DISABLED_1_ID,
        "email": "disabled@example.com",
        "role": "authenticated",
        "user_metadata": {"display_name": "Disabled User"},
        "app_metadata": {},
    },
}


def fake_verifier(token: str) -> dict:
    claims = TOKENS.get(token)
    if not claims:
        raise UnauthorizedError("Invalid or expired authentication token.")
    return claims


@pytest.fixture()
def fake_db():
    return FakeSupabaseClient()


@pytest.fixture()
def app(fake_db):
    application = create_app(
        {
            "TESTING": True,
            "APP_ENV": "test",
            "SUPABASE_DB": fake_db,
            "AUTH_VERIFIER": fake_verifier,
        }
    )
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}
