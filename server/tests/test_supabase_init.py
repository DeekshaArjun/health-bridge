"""Tests verifying Supabase config readiness and real HS256 JWT verification."""

from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app import create_app
from app.integrations.supabase_client import get_supabase_status, verify_access_token
from app.utils.errors import ServiceUnavailableError, UnauthorizedError
from tests.fake_supabase import FakeSupabaseClient

TEST_JWT_SECRET = "unit-test-only-supabase-jwt-secret-min-32-bytes"


def test_supabase_status_detects_missing_or_placeholder_config(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_JWT_SECRET", raising=False)

    app = create_app(
        {
            "TESTING": True,
            "SUPABASE_URL": "https://your-project-ref.supabase.co",
            "SUPABASE_SERVICE_ROLE_KEY": "your-supabase-service-role-key",
            "SUPABASE_JWT_SECRET": "your-supabase-jwt-secret",
        }
    )
    with app.app_context():
        status = get_supabase_status()
        assert status["supabaseUrlConfigured"] is False
        assert status["serviceRoleConfigured"] is False
        assert status["jwtSecretConfigured"] is False

        with pytest.raises(ServiceUnavailableError):
            verify_access_token("dummy-token")


def test_unconfigured_protected_route_returns_safe_503_without_secrets(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_JWT_SECRET", raising=False)

    app = create_app(
        {
            "TESTING": True,
            "SUPABASE_URL": "",
            "SUPABASE_SERVICE_ROLE_KEY": "",
            "SUPABASE_JWT_SECRET": "",
        }
    )
    client = app.test_client()

    res = client.get("/api/v1/me", headers={"Authorization": "Bearer any-token"})
    assert res.status_code == 503
    body = res.get_json()
    assert body["error"]["code"] == "SERVICE_UNAVAILABLE"
    assert "service_role" not in body["error"]["message"].lower()


def test_real_hs256_jwt_verification_and_role_claim_isolation(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_JWT_SECRET", raising=False)

    fake_db = FakeSupabaseClient()
    app = create_app(
        {
            "TESTING": True,
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_JWT_SECRET": TEST_JWT_SECRET,
            "SUPABASE_DB": fake_db,
        }
    )
    client = app.test_client()

    now = datetime.now(timezone.utc)
    # Even if user_metadata tries to claim role='admin', server ignores user_metadata and creates citizen
    token = jwt.encode(
        {
            "sub": "99999999-9999-4999-8999-999999999999",
            "aud": "authenticated",
            "email": "citizen.jwt@example.com",
            "role": "authenticated",
            "user_metadata": {"display_name": "JWT Citizen", "role": "admin"},
            "app_metadata": {},
            "exp": now + timedelta(minutes=15),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )

    res = client.get("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    profile = res.get_json()["data"]
    assert profile["uid"] == "99999999-9999-4999-8999-999999999999"
    assert profile["role"] == "citizen"
    assert profile["displayName"] == "JWT Citizen"

    # Expired or tampered token is rejected with 401
    bad_token = jwt.encode(
        {
            "sub": "99999999-9999-4999-8999-999999999999",
            "aud": "authenticated",
            "exp": now - timedelta(minutes=5),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )
    bad_res = client.get("/api/v1/me", headers={"Authorization": f"Bearer {bad_token}"})
    assert bad_res.status_code == 401
