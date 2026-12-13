"""PostgreSQL repositories for public.referrals and public.referral_events."""

from app.models.constants import TABLES
from app.repositories.base import BaseRepository
from app.validation.validators import validate_referral_transition


class ReferralEventsRepository(BaseRepository):
    table_name = TABLES["referral_events"]

    def append_event(
        self,
        referral_id: str,
        actor_id: str,
        actor_role: str,
        event_type: str,
        note: str | None = None,
    ) -> dict:
        payload = {
            "referralId": referral_id,
            "actorId": actor_id,
            "actorRole": actor_role,
            "eventType": event_type,
            "note": note,
            "createdAt": self.utc_now_iso(),
        }
        return self.create(payload, with_timestamps=False)

    def list_for_referral(self, referral_id: str, limit: int = 50, cursor: str | None = None):
        items, next_cursor = self.query_paginated(
            where_clauses=[("referralId", "==", referral_id)],
            limit=limit,
            cursor=cursor,
        )
        items.sort(key=lambda item: (item.get("createdAt") or "", item.get("id") or ""))
        return items, next_cursor


class ReferralsRepository(BaseRepository):
    table_name = TABLES["referrals"]

    def get_by_idempotency_key(self, user_id: str, idempotency_key: str) -> dict | None:
        items, _ = self.query_paginated(
            where_clauses=[
                ("userId", "==", user_id),
                ("idempotencyKey", "==", idempotency_key),
            ],
            limit=1,
        )
        return items[0] if items else None

    def create_referral(self, data: dict, actor_id: str, actor_role: str) -> dict:
        payload = dict(data)
        payload.setdefault("status", "SENT")
        payload.setdefault("assignedWorkerIds", [])
        referral = self.create(payload)
        ReferralEventsRepository(self.db).append_event(
            referral_id=referral["id"],
            actor_id=actor_id,
            actor_role=actor_role,
            event_type="SENT",
        )
        return referral

    def transition_status(
        self,
        referral_id: str,
        next_status: str,
        actor_id: str,
        actor_role: str,
        extra_updates: dict | None = None,
        note: str | None = None,
    ) -> dict:
        current = self.get_or_404(referral_id, "Referral not found.")
        validate_referral_transition(current["status"], next_status)
        updates = {"status": next_status}
        if extra_updates:
            updates.update(extra_updates)
        updated = self.update(referral_id, updates)
        ReferralEventsRepository(self.db).append_event(
            referral_id=referral_id,
            actor_id=actor_id,
            actor_role=actor_role,
            event_type=next_status,
            note=note,
        )
        return updated

    def list_for_citizen(self, user_id: str, limit: int = 20, cursor: str | None = None):
        return self.query_paginated(where_clauses=[("userId", "==", user_id)], limit=limit, cursor=cursor)

    def list_for_provider(self, provider_id: str, limit: int = 20, cursor: str | None = None):
        return self.query_paginated(
            where_clauses=[("providerId", "==", provider_id)],
            limit=limit,
            cursor=cursor,
        )

    def list_for_worker(self, worker_id: str, limit: int = 20, cursor: str | None = None):
        return self.query_paginated(
            where_clauses=[("assignedWorkerIds", "array_contains", worker_id)],
            limit=limit,
            cursor=cursor,
        )

    def list_all(self, limit: int = 20, cursor: str | None = None):
        return self.query_paginated(limit=limit, cursor=cursor)
