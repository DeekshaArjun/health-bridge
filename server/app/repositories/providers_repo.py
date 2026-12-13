"""PostgreSQL repository for public.providers."""

import uuid

from app.models.constants import TABLES
from app.repositories.base import BaseRepository
from app.utils.errors import NotFoundError
from app.validation.validators import validate_provider_record


def deterministic_provider_uuid(slug: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"healthbridge.provider.{slug}"))


def _is_uuid(value: str) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except (ValueError, TypeError):
        return False


def _matches_search(item: dict, query_text: str) -> bool:
    needle = query_text.strip().lower()
    if not needle:
        return True
    haystacks = [
        item.get("locality") or "",
        item.get("address") or "",
    ]
    for field in ("name", "description"):
        val = item.get(field)
        if isinstance(val, dict):
            haystacks.extend(str(v) for v in val.values() if v)
        elif val:
            haystacks.append(str(val))
    return any(needle in text.lower() for text in haystacks)


class ProvidersRepository(BaseRepository):
    table_name = TABLES["providers"]

    def get_by_id(self, row_id: str) -> dict | None:
        if _is_uuid(row_id):
            return super().get_by_id(row_id)
        response = (
            self.db.table(self.table_name)
            .select("*")
            .eq("slug", row_id)
            .limit(1)
            .execute()
        )
        rows = getattr(response, "data", None) or []
        return self.from_db_row(rows[0]) if rows else None

    def get_or_404(self, row_id: str, message: str = "Provider not found.") -> dict:
        doc = self.get_by_id(row_id)
        if doc is None:
            raise NotFoundError(message)
        return doc

    def upsert_provider(self, slug_or_id: str, data: dict) -> dict:
        validate_provider_record(data)
        payload = dict(data)
        if _is_uuid(slug_or_id):
            row_id = slug_or_id
        else:
            payload.setdefault("slug", slug_or_id)
            row_id = deterministic_provider_uuid(slug_or_id)
        return self.upsert(row_id, payload)

    def list_public_providers(
        self,
        category: str | None = None,
        district: str | None = None,
        locality: str | None = None,
        search_text: str | None = None,
        include_demo: bool = False,
        limit: int = 20,
        cursor: str | None = None,
        extra_predicate=None,
    ) -> tuple[list[dict], str | None]:
        """List active providers; exclude unverified/demo records unless include_demo is True."""
        where_clauses = [("active", "==", True)]
        if district:
            where_clauses.append(("district", "==", district))

        def _matches(item: dict) -> bool:
            status = item.get("verificationStatus")
            is_demo = bool(item.get("isDemo", False))

            if status == "rejected":
                return False
            if not include_demo:
                if is_demo or status != "verified":
                    return False
            if category and category not in (item.get("categories") or []):
                return False
            if locality and item.get("locality") != locality:
                return False
            if search_text and not _matches_search(item, search_text):
                return False
            if extra_predicate and not extra_predicate(item):
                return False
            return True

        return self.query_paginated(
            where_clauses=where_clauses,
            limit=limit,
            cursor=cursor,
            predicate=_matches,
        )

    def list_admin_providers(
        self,
        category: str | None = None,
        locality: str | None = None,
        verification_status: str | None = None,
        search_text: str | None = None,
        active_only: bool | None = None,
        limit: int = 20,
        cursor: str | None = None,
    ) -> tuple[list[dict], str | None]:
        """List all providers (including pending/rejected/inactive) for admin management."""
        where_clauses = []
        if locality:
            where_clauses.append(("locality", "==", locality))
        if verification_status:
            where_clauses.append(("verificationStatus", "==", verification_status))
        if active_only is not None:
            where_clauses.append(("active", "==", active_only))

        def _matches(item: dict) -> bool:
            if category and category not in (item.get("categories") or []):
                return False
            if search_text and not _matches_search(item, search_text):
                return False
            return True

        return self.query_paginated(
            where_clauses=where_clauses,
            limit=limit,
            cursor=cursor,
            predicate=_matches if (category or search_text) else None,
        )
