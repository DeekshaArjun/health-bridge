"""In-memory PostgreSQL/PostgREST test double matching supabase-py table queries."""

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import uuid


@dataclass
class FakeAPIResponse:
    data: list[dict]


class FakeTableQuery:
    def __init__(self, rows: dict[str, dict], table_name: str):
        self._rows = rows
        self._table_name = table_name
        self._mode = "select"
        self._filters: list[tuple[str, str, object]] = []
        self._order_col: str | None = None
        self._limit: int | None = None
        self._payload = None
        self._on_conflict: str | None = None

    def select(self, _columns: str = "*") -> "FakeTableQuery":
        self._mode = "select"
        return self

    def insert(self, payload: dict) -> "FakeTableQuery":
        self._mode = "insert"
        self._payload = deepcopy(payload)
        return self

    def upsert(self, payload: dict, on_conflict: str = "id") -> "FakeTableQuery":
        self._mode = "upsert"
        self._payload = deepcopy(payload)
        self._on_conflict = on_conflict
        return self

    def update(self, payload: dict) -> "FakeTableQuery":
        self._mode = "update"
        self._payload = deepcopy(payload)
        return self

    def eq(self, column: str, value) -> "FakeTableQuery":
        self._filters.append((column, "eq", value))
        return self

    def contains(self, column: str, value: list) -> "FakeTableQuery":
        self._filters.append((column, "contains", value))
        return self

    def gt(self, column: str, value) -> "FakeTableQuery":
        self._filters.append((column, "gt", value))
        return self

    def in_(self, column: str, values: list) -> "FakeTableQuery":
        self._filters.append((column, "in", list(values)))
        return self

    def order(self, column: str) -> "FakeTableQuery":
        self._order_col = column
        return self

    def limit(self, count: int) -> "FakeTableQuery":
        self._limit = count
        return self

    def _matches(self, row: dict) -> bool:
        for col, op, val in self._filters:
            actual = row.get(col)
            if op == "eq" and actual != val:
                return False
            if op == "contains":
                if not isinstance(actual, list) or not all(v in actual for v in val):
                    return False
            if op == "gt" and (actual is None or str(actual) <= str(val)):
                return False
            if op == "in" and actual not in val:
                return False
        return True

    def execute(self) -> FakeAPIResponse:
        now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

        if self._mode == "insert":
            row = deepcopy(self._payload)
            row_id = row.get("id") or str(uuid.uuid4())
            row["id"] = row_id
            row.setdefault("created_at", now)
            self._rows[row_id] = row
            return FakeAPIResponse(data=[deepcopy(row)])

        if self._mode == "upsert":
            row = deepcopy(self._payload)
            conflict_cols = [c.strip() for c in (self._on_conflict or "id").split(",")]
            existing_id = None
            for rid, existing in self._rows.items():
                if all(existing.get(col) == row.get(col) and row.get(col) is not None for col in conflict_cols):
                    existing_id = rid
                    break

            row_id = existing_id or row.get("id") or str(uuid.uuid4())
            if row_id in self._rows:
                merged = deepcopy(self._rows[row_id])
                merged.update(row)
                merged["id"] = row_id
                self._rows[row_id] = merged
                return FakeAPIResponse(data=[deepcopy(merged)])
            row["id"] = row_id
            row.setdefault("created_at", now)
            self._rows[row_id] = row
            return FakeAPIResponse(data=[deepcopy(row)])

        if self._mode == "update":
            updated_rows = []
            for rid, row in self._rows.items():
                if self._matches(row):
                    row.update(deepcopy(self._payload))
                    updated_rows.append(deepcopy(row))
            return FakeAPIResponse(data=updated_rows)

        # Select mode
        matched = [deepcopy(row) for row in self._rows.values() if self._matches(row)]
        if self._order_col:
            matched.sort(key=lambda r: str(r.get(self._order_col) or ""))
        if self._limit is not None:
            matched = matched[: self._limit]
        return FakeAPIResponse(data=matched)


class FakeSupabaseClient:
    def __init__(self):
        self._tables: dict[str, dict[str, dict]] = {}

    def table(self, name: str) -> FakeTableQuery:
        rows = self._tables.setdefault(name, {})
        return FakeTableQuery(rows, name)
