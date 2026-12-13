"""PostgreSQL repository for public.schemes."""

import uuid

from app.models.constants import TABLES
from app.repositories.base import BaseRepository
from app.utils.errors import NotFoundError
from app.validation.validators import validate_scheme_record


def deterministic_scheme_uuid(slug: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"healthbridge.scheme.{slug}"))


def _is_uuid(value: str) -> bool:
    try:
        uuid.UUID(str(value))
        return True
    except (ValueError, TypeError):
        return False


class SchemesRepository(BaseRepository):
    table_name = TABLES["schemes"]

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

    def get_or_404(self, row_id: str, message: str = "Scheme not found.") -> dict:
        doc = self.get_by_id(row_id)
        if doc is None:
            raise NotFoundError(message)
        return doc

    def upsert_scheme(self, slug_or_id: str, data: dict) -> dict:
        validate_scheme_record(data)
        payload = dict(data)
        if _is_uuid(slug_or_id):
            row_id = slug_or_id
        else:
            payload.setdefault("slug", slug_or_id)
            row_id = deterministic_scheme_uuid(slug_or_id)
        return self.upsert(row_id, payload)

    def list_public_schemes(
        self,
        category: str | None = None,
        district: str | None = None,
        include_demo: bool = False,
        limit: int = 20,
        cursor: str | None = None,
        extra_predicate=None,
    ) -> tuple[list[dict], str | None]:
        """List active schemes, keeping verified schemes strictly distinct from demo/unverified ones."""
        where_clauses = [("active", "==", True)]
        if category:
            where_clauses.append(("category", "==", category))

        def _matches(item: dict) -> bool:
            status = item.get("verificationStatus")
            is_demo = bool(item.get("isDemo", False))

            if status == "inactive":
                return False
            if not include_demo:
                if is_demo or status != "verified":
                    return False

            if district:
                districts = item.get("districts") or []
                coverage = item.get("coverage")
                if district not in districts and "ALL" not in districts and coverage not in ("state", "national"):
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

    def list_admin_schemes(
        self,
        category: str | None = None,
        verification_status: str | None = None,
        search_text: str | None = None,
        active_only: bool | None = None,
        limit: int = 20,
        cursor: str | None = None,
    ) -> tuple[list[dict], str | None]:
        """List all schemes (including inactive/needs_review) for admin management."""
        where_clauses = []
        if category:
            where_clauses.append(("category", "==", category))
        if verification_status:
            where_clauses.append(("verificationStatus", "==", verification_status))
        if active_only is not None:
            where_clauses.append(("active", "==", active_only))

        needle = (search_text or "").strip().lower()

        def _matches(item: dict) -> bool:
            if not needle:
                return True
            haystack = []
            for field in ("name", "department", "description"):
                val = item.get(field)
                if isinstance(val, dict):
                    haystack.extend(str(v) for v in val.values() if v)
                elif val:
                    haystack.append(str(val))
            haystack.append(item.get("sourceTitle") or "")
            return any(needle in text.lower() for text in haystack)

        return self.query_paginated(
            where_clauses=where_clauses,
            limit=limit,
            cursor=cursor,
            predicate=_matches if needle else None,
        )
