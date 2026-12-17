"""Repository ports (§5.10). Domain code depends on these, never on a driver.

V1 ships MongoDB implementations (framework/storage/mongo). Alternative engines
(PostgreSQL in framework/storage/_deferred/postgres) implement the same ports in
a later phase without changing any caller.
"""
from __future__ import annotations

from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class Repository(Protocol):
    """Generic async CRUD over a single aggregate/collection.

    Every read/write is scoped by ``tenant_id`` (V1 tenant isolation — ADR-007).
    """

    collection: str

    async def get(self, tenant_id: str, id: str) -> dict[str, Any] | None: ...
    async def find(self, tenant_id: str, query: dict[str, Any],
                   limit: int = 50) -> list[dict[str, Any]]: ...
    async def insert(self, tenant_id: str, doc: dict[str, Any]) -> str: ...
    async def update(self, tenant_id: str, id: str, patch: dict[str, Any]) -> None: ...
    async def delete(self, tenant_id: str, id: str) -> None: ...


# Canonical V1 collections (see FRAMEWORK_DESIGN.md §5.10).
COLLECTIONS = (
    "users",
    "conversations",
    "sessions",            # TTL index on `expires_at`
    "workflow_state",
    "agent_state",
    "projects",
    "business_records",
    "resources",           # resource/credential ledger (§14)
)
