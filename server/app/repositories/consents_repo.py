"""PostgreSQL repository for public.consents."""

from app.models.constants import TABLES
from app.repositories.base import BaseRepository
from app.validation.validators import validate_consent_record


class ConsentsRepository(BaseRepository):
    table_name = TABLES["consents"]

    def create_consent(self, data: dict, consent_id: str | None = None) -> dict:
        payload = dict(data)
        payload.setdefault("status", "granted")
        validate_consent_record(payload)
        payload["grantedAt"] = self.utc_now_iso()
        return self.create(payload, row_id=consent_id, with_timestamps=False)

    def withdraw_consent(self, consent_id: str) -> dict:
        return self.update(
            consent_id,
            {"status": "withdrawn", "withdrawnAt": self.utc_now_iso()},
            with_updated_at=False,
        )

    def list_for_user(self, user_id: str, limit: int = 20, cursor: str | None = None):
        return self.query_paginated(
            where_clauses=[("userId", "==", user_id)],
            limit=limit,
            cursor=cursor,
        )
