"""PostgreSQL repository for public.needs."""

from app.models.constants import TABLES
from app.repositories.base import BaseRepository


class NeedsRepository(BaseRepository):
    table_name = TABLES["needs"]

    def create_need(self, data: dict, need_id: str | None = None) -> dict:
        payload = dict(data)
        payload.setdefault("status", "active")
        payload.setdefault("assignedWorkerIds", [])
        return self.create(payload, row_id=need_id)

    def list_for_user(self, user_id: str, limit: int = 20, cursor: str | None = None):
        return self.query_paginated(
            where_clauses=[("userId", "==", user_id)],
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
