"""PostgreSQL repositories for public.confirmations and public.audit_logs."""

from app.models.constants import TABLES
from app.repositories.base import BaseRepository
from app.validation.validators import validate_confirmation_type


class ConfirmationsRepository(BaseRepository):
    table_name = TABLES["confirmations"]

    def record_confirmation(self, referral_id: str, confirmed_by: str, confirmation_type: str) -> dict:
        """Enforce one confirmation per required type per referral via unique constraint."""
        validate_confirmation_type(confirmation_type)
        payload = {
            "referralId": referral_id,
            "confirmedBy": confirmed_by,
            "confirmationType": confirmation_type,
            "confirmedAt": self.utc_now_iso(),
        }
        response = (
            self.db.table(self.table_name)
            .upsert(self.to_db_row(payload), on_conflict="referral_id,confirmation_type")
            .execute()
        )
        rows = getattr(response, "data", None) or []
        return self.from_db_row(rows[0]) if rows else payload

    def list_for_referral(self, referral_id: str) -> list[dict]:
        items, _ = self.query_paginated(
            where_clauses=[("referralId", "==", referral_id)],
            limit=10,
        )
        return items


class AuditLogsRepository(BaseRepository):
    table_name = TABLES["audit_logs"]

    def record(
        self,
        actor_id: str,
        action: str,
        resource_type: str,
        resource_id: str,
        request_id: str,
    ) -> dict:
        payload = {
            "actorId": actor_id,
            "action": action,
            "resourceType": resource_type,
            "resourceId": resource_id,
            "requestId": request_id,
            "createdAt": self.utc_now_iso(),
        }
        return self.create(payload, with_timestamps=False)

    def list_recent(self, limit: int = 30, cursor: str | None = None):
        items, next_cursor = self.query_paginated(limit=limit, cursor=cursor)
        items.sort(key=lambda item: item.get("createdAt") or "", reverse=True)
        return items, next_cursor


class BenefitFeedbackRepository(BaseRepository):
    """Repository for citizen benefit receipt and outcome feedback on schemes or providers."""

    table_name = TABLES["benefit_feedback"]

    def create_feedback(self, record: dict) -> dict:
        return self.create(record)

    def list_for_user(self, user_id: str, limit: int = 20, cursor: str | None = None):
        items, next_cursor = self.query_paginated(
            where_clauses=[("userId", "==", user_id)],
            limit=limit,
            cursor=cursor,
        )
        items.sort(key=lambda item: item.get("createdAt") or "", reverse=True)
        return items, next_cursor

    def list_all(
        self,
        target_type: str | None = None,
        outcome_status: str | None = None,
        limit: int = 30,
        cursor: str | None = None,
    ):
        where_clauses = []
        if target_type:
            where_clauses.append(("targetType", "==", target_type))
        if outcome_status:
            where_clauses.append(("outcomeStatus", "==", outcome_status))
        items, next_cursor = self.query_paginated(
            where_clauses=where_clauses,
            limit=limit,
            cursor=cursor,
        )
        items.sort(key=lambda item: item.get("createdAt") or "", reverse=True)
        return items, next_cursor
