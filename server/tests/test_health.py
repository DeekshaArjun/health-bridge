"""Tests for the Phase 1 Flask foundation and health endpoint."""

from app import create_app


def test_health_endpoint_returns_ok():
    app = create_app({"TESTING": True, "APP_ENV": "test"})
    client = app.test_client()

    response = client.get("/api/v1/health")
    assert response.status_code == 200

    body = response.get_json()
    assert body["data"]["status"] == "ok"
    assert body["data"]["service"] == "healthbridge-ai-api"
    assert body["data"]["environment"] == "test"
    assert body["data"]["timestamp"].endswith("Z")
    assert body["meta"]["requestId"]
    assert response.headers.get("X-Request-Id") == body["meta"]["requestId"]


def test_health_endpoint_preserves_incoming_request_id():
    app = create_app({"TESTING": True})
    client = app.test_client()

    response = client.get("/api/v1/health", headers={"X-Request-Id": "req-test-123"})
    assert response.status_code == 200
    body = response.get_json()
    assert body["meta"]["requestId"] == "req-test-123"


def test_unknown_route_returns_standard_error_envelope():
    app = create_app({"TESTING": True})
    client = app.test_client()

    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404

    body = response.get_json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert "message" in body["error"]
    assert body["error"]["details"] == []
    assert body["error"]["requestId"]
