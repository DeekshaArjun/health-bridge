"""Supabase client and JWT verification integration (strictly server-side)."""

import os

import jwt
from jwt import PyJWKClient
from flask import current_app
from supabase import Client, create_client

from app.utils.errors import ServiceUnavailableError, UnauthorizedError

PLACEHOLDER_PREFIXES = ("your-", "https://your-")


def _is_placeholder(value: str) -> bool:
    lowered = (value or "").strip().lower()
    return not lowered or any(lowered.startswith(prefix) for prefix in PLACEHOLDER_PREFIXES)


def _read_setting(key: str) -> str:
    if key in current_app.config:
        return (current_app.config.get(key) or "").strip()
    return (os.getenv(key) or "").strip()


def _get_supabase_settings() -> tuple[str, str, str]:
    url = _read_setting("SUPABASE_URL").rstrip("/")
    service_key = _read_setting("SUPABASE_SERVICE_ROLE_KEY")
    jwt_secret = _read_setting("SUPABASE_JWT_SECRET")
    return url, service_key, jwt_secret


def get_supabase_status() -> dict:
    """Return safe boolean readiness diagnostics without exposing keys or URLs."""
    url, service_key, jwt_secret = _get_supabase_settings()
    return {
        "supabaseUrlConfigured": not _is_placeholder(url),
        "serviceRoleConfigured": not _is_placeholder(service_key),
        "jwtSecretConfigured": not _is_placeholder(jwt_secret),
    }


def get_supabase_client() -> Client:
    """Return an injected test DB client or a real Supabase service-role client."""
    custom_db = current_app.config.get("SUPABASE_DB")
    if custom_db is not None:
        return custom_db

    cached = current_app.extensions.get("supabase_client")
    if cached is not None:
        return cached

    url, service_key, _ = _get_supabase_settings()
    if _is_placeholder(url) or _is_placeholder(service_key):
        raise ServiceUnavailableError(
            "Supabase is not configured. Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in server/.env."
        )

    try:
        client = create_client(url, service_key)
        current_app.extensions["supabase_client"] = client
        return client
    except Exception as exc:
        raise ServiceUnavailableError("Unable to initialize Supabase client.") from exc


def verify_access_token(access_token: str) -> dict:
    """Verify a Supabase Auth JWT securely using HS256 secret, JWKS, or Auth API."""
    custom_verifier = current_app.config.get("AUTH_VERIFIER")
    if custom_verifier is not None:
        return custom_verifier(access_token)

    url, service_key, jwt_secret = _get_supabase_settings()
    if _is_placeholder(url) and _is_placeholder(jwt_secret):
        raise ServiceUnavailableError(
            "Supabase authentication is not configured. Set SUPABASE_URL and SUPABASE_JWT_SECRET in server/.env."
        )

    try:
        header = jwt.get_unverified_header(access_token)
        alg = header.get("alg", "HS256")
    except Exception as exc:
        raise UnauthorizedError("Invalid or malformed authentication token.") from exc

    # Verify symmetric HS256 tokens locally when SUPABASE_JWT_SECRET is provided
    if alg == "HS256" and not _is_placeholder(jwt_secret):
        try:
            return jwt.decode(
                access_token,
                jwt_secret,
                algorithms=["HS256"],
                audience="authenticated",
            )
        except Exception as exc:
            raise UnauthorizedError("Invalid or expired authentication token.") from exc

    # Verify asymmetric RS256/ES256 tokens using Supabase JWKS endpoint
    if alg in ("RS256", "ES256") and not _is_placeholder(url):
        try:
            jwks_client = PyJWKClient(f"{url}/auth/v1/.well-known/jwks.json")
            signing_key = jwks_client.get_signing_key_from_jwt(access_token)
            return jwt.decode(
                access_token,
                signing_key.key,
                algorithms=[alg],
                audience="authenticated",
            )
        except Exception as exc:
            raise UnauthorizedError("Invalid or expired authentication token.") from exc

    # Fallback: validate token directly against Supabase Auth server if service-role key is set
    if not _is_placeholder(url) and not _is_placeholder(service_key):
        client = get_supabase_client()
        try:
            user_response = client.auth.get_user(access_token)
            user = getattr(user_response, "user", None)
            if not user or not getattr(user, "id", None):
                raise UnauthorizedError("Invalid or expired authentication token.")
            return {
                "sub": user.id,
                "email": getattr(user, "email", None),
                "user_metadata": getattr(user, "user_metadata", None) or {},
                "app_metadata": getattr(user, "app_metadata", None) or {},
            }
        except UnauthorizedError:
            raise
        except Exception as exc:
            raise UnauthorizedError("Invalid or expired authentication token.") from exc

    raise ServiceUnavailableError(
        "Supabase JWT verification is not configured. Set SUPABASE_JWT_SECRET or SUPABASE_URL."
    )
