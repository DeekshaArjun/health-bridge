"""PostgreSQL repository for public.users."""

from app.models.categories import DEFAULT_DISTRICT, MYSURU_LOCALITIES
from app.models.constants import LANGUAGES, TABLES
from app.repositories.base import BaseRepository
from app.validation.validators import validate_user_record


class UsersRepository(BaseRepository):
    table_name = TABLES["users"]

    def get_or_create_citizen(
        self,
        uid: str,
        email: str | None = None,
        display_name: str | None = None,
        trusted_role: str | None = None,
        trusted_provider_id: str | None = None,
        preferred_language: str | None = None,
        locality: str | None = None,
    ) -> dict:
        """Load an existing user profile or safely bootstrap a new citizen record."""
        existing = self.get_by_id(uid)
        if existing is not None:
            return existing

        # Self-registration defaults strictly to citizen unless trusted server claim specifies role
        role = trusted_role if trusted_role in ("citizen", "health_worker", "provider", "admin") else "citizen"
        safe_name = (display_name or "").strip() or (email.split("@")[0] if email else "Citizen")
        safe_lang = preferred_language if preferred_language in LANGUAGES else "en"
        safe_locality = locality if locality in MYSURU_LOCALITIES else None

        record = {
            "displayName": safe_name,
            "email": email,
            "phone": None,
            "role": role,
            "preferredLanguage": safe_lang,
            "district": DEFAULT_DISTRICT,
            "locality": safe_locality,
            "status": "active",
        }
        if role == "provider" and trusted_provider_id:
            record["providerId"] = trusted_provider_id

        validate_user_record(record)
        return self.create(record, row_id=uid)

    def update_profile(self, uid: str, updates: dict) -> dict:
        """Update permitted profile fields for an existing user."""
        return self.update(uid, updates)
