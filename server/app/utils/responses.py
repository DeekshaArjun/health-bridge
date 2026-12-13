"""Standardized API response helpers matching API.md."""

from flask import g, jsonify


def get_request_id() -> str:
    """Return the current request ID stored on flask.g."""
    return getattr(g, "request_id", "unknown")


def success_response(data, status_code: int = 200, meta: dict | None = None):
    """Build a standard JSON success envelope."""
    response_meta = {"requestId": get_request_id()}
    if meta:
        response_meta.update(meta)
    return jsonify({"data": data, "meta": response_meta}), status_code


def error_response(
    code: str,
    message: str,
    status_code: int = 400,
    details: list | None = None,
):
    """Build a safe JSON error envelope without exposing stack traces."""
    return (
        jsonify(
            {
                "error": {
                    "code": code,
                    "message": message,
                    "details": details or [],
                    "requestId": get_request_id(),
                }
            }
        ),
        status_code,
    )
