"""Reusable PostgreSQL base repository backed by Supabase PostgREST."""

from datetime import datetime, timezone

from app.integrations.supabase_client import get_supabase_client
from app.utils.errors import NotFoundError
from app.validation.validators import serialize_document

# Canonical mapping between PostgreSQL snake_case columns and API camelCase fields
CAMEL_TO_SNAKE = {
    "displayName": "display_name",
    "providerId": "provider_id",
    "preferredLanguage": "preferred_language",
    "createdAt": "created_at",
    "updatedAt": "updated_at",
    "userId": "user_id",
    "assignedWorkerIds": "assigned_worker_ids",
    "createdBy": "created_by",
    "authoritativeCriteriaText": "authoritative_criteria_text",
    "eligibilityRules": "eligibility_rules",
    "requiredDocuments": "required_documents",
    "applicationSteps": "application_steps",
    "officialUrl": "official_url",
    "sourceTitle": "source_title",
    "lastVerifiedAt": "last_verified_at",
    "verificationStatus": "verification_status",
    "isDemo": "is_demo",
    "contactMethod": "contact_method",
    "availabilityStatus": "availability_status",
    "availabilityUpdatedAt": "availability_updated_at",
    "verificationNote": "verification_note",
    "verificationSource": "verification_source",
    "needId": "need_id",
    "sharedFields": "shared_fields",
    "grantedAt": "granted_at",
    "withdrawnAt": "withdrawn_at",
    "recordedBy": "recorded_by",
    "providerName": "provider_name",
    "providerIsDemo": "provider_is_demo",
    "consentId": "consent_id",
    "sharedSummary": "shared_summary",
    "idempotencyKey": "idempotency_key",
    "acceptedAt": "accepted_at",
    "declinedAt": "declined_at",
    "deliveredAt": "delivered_at",
    "completedAt": "completed_at",
    "referralId": "referral_id",
    "actorId": "actor_id",
    "actorRole": "actor_role",
    "eventType": "event_type",
    "confirmedBy": "confirmed_by",
    "confirmationType": "confirmation_type",
    "confirmedAt": "confirmed_at",
    "resourceType": "resource_type",
    "resourceId": "resource_id",
    "requestId": "request_id",
    "targetType": "target_type",
    "targetId": "target_id",
    "targetName": "target_name",
    "outcomeStatus": "outcome_status",
    "receivedBenefit": "received_benefit",
}

SNAKE_TO_CAMEL = {v: k for k, v in CAMEL_TO_SNAKE.items()}


def _serialize_db_value(value):
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        else:
            value = value.astimezone(timezone.utc)
        return value.isoformat().replace("+00:00", "Z")
    return value


class BaseRepository:
    """Base PostgreSQL repository encapsulating Supabase table operations."""

    table_name: str = ""

    def __init__(self, db=None):
        self._db = db

    @property
    def db(self):
        return self._db if self._db is not None else get_supabase_client()

    @staticmethod
    def utc_now_iso() -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    @staticmethod
    def to_db_row(data: dict) -> dict:
        row = {}
        for key, value in data.items():
            col = CAMEL_TO_SNAKE.get(key, key)
            row[col] = _serialize_db_value(value)
        return row

    @staticmethod
    def from_db_row(row: dict | None) -> dict | None:
        if row is None:
            return None
        mapped = {}
        for col, value in row.items():
            key = SNAKE_TO_CAMEL.get(col, col)
            mapped[key] = value
        return serialize_document(mapped)

    def get_by_id(self, row_id: str) -> dict | None:
        response = (
            self.db.table(self.table_name)
            .select("*")
            .eq("id", row_id)
            .limit(1)
            .execute()
        )
        rows = getattr(response, "data", None) or []
        return self.from_db_row(rows[0]) if rows else None

    def get_or_404(self, row_id: str, message: str = "Resource not found.") -> dict:
        doc = self.get_by_id(row_id)
        if doc is None:
            raise NotFoundError(message)
        return doc

    def create(self, data: dict, row_id: str | None = None, with_timestamps: bool = True) -> dict:
        payload = dict(data)
        if row_id:
            payload["id"] = row_id
        if with_timestamps:
            now = self.utc_now_iso()
            payload.setdefault("createdAt", now)
            payload.setdefault("updatedAt", now)

        response = (
            self.db.table(self.table_name)
            .insert(self.to_db_row(payload))
            .execute()
        )
        rows = getattr(response, "data", None) or []
        return self.from_db_row(rows[0]) if rows else self.get_by_id(row_id)

    def upsert(self, row_id: str, data: dict, on_conflict: str = "id") -> dict:
        payload = dict(data)
        if row_id and on_conflict == "id":
            payload["id"] = row_id
        now = self.utc_now_iso()
        payload.setdefault("createdAt", now)
        payload["updatedAt"] = now

        response = (
            self.db.table(self.table_name)
            .upsert(self.to_db_row(payload), on_conflict=on_conflict)
            .execute()
        )
        rows = getattr(response, "data", None) or []
        return self.from_db_row(rows[0]) if rows else self.get_by_id(row_id)

    def update(self, row_id: str, updates: dict, with_updated_at: bool = True) -> dict:
        self.get_or_404(row_id, "Resource not found.")
        payload = dict(updates)
        if with_updated_at:
            payload["updatedAt"] = self.utc_now_iso()

        response = (
            self.db.table(self.table_name)
            .update(self.to_db_row(payload))
            .eq("id", row_id)
            .execute()
        )
        rows = getattr(response, "data", None) or []
        return self.from_db_row(rows[0]) if rows else self.get_by_id(row_id)

    def query_paginated(
        self,
        where_clauses: list[tuple[str, str, object]] | None = None,
        limit: int = 20,
        cursor: str | None = None,
        predicate=None,
    ) -> tuple[list[dict], str | None]:
        """Run a bounded PostgREST query with optional predicate and UUID cursor pagination."""
        batch_size = max(limit * 3, 50) if predicate else limit + 1
        results: list[dict] = []
        last_seen_id = cursor
        exhausted = False

        while len(results) <= limit and not exhausted:
            query = self.db.table(self.table_name).select("*")
            for field, op, value in where_clauses or []:
                col = CAMEL_TO_SNAKE.get(field, field)
                if op == "==":
                    query = query.eq(col, value)
                elif op == "array_contains":
                    query = query.contains(col, [value])

            if last_seen_id:
                query = query.gt("id", last_seen_id)

            query = query.order("id").limit(batch_size)
            response = query.execute()
            rows = getattr(response, "data", None) or []

            if len(rows) < batch_size:
                exhausted = True
            if not rows:
                break

            for raw_row in rows:
                item = self.from_db_row(raw_row)
                last_seen_id = item["id"]
                if predicate and not predicate(item):
                    continue
                results.append(item)
                if len(results) > limit:
                    break

        has_more = len(results) > limit
        page_items = results[:limit]
        next_cursor = page_items[-1]["id"] if has_more and page_items else None
        return page_items, next_cursor
