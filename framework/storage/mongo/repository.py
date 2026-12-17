"""MongoDB-backed Repository (§5.10). The V1 default for every aggregate.

Implements the `Repository` port. Every operation is scoped by `tenant_id`
at this layer, which is how V1 enforces tenant isolation (ADR-007) without
Postgres row-level security.
"""
from __future__ import annotations

from typing import Any

from framework.storage.mongo.client import get_db


class MongoRepository:
    """One instance per collection. Resolved via the `aegis.repositories` entry point."""

    def __init__(self, collection: str) -> None:
        self.collection = collection

    @property
    def _col(self):
        return get_db()[self.collection]

    @staticmethod
    def _scoped(tenant_id: str, query: dict[str, Any]) -> dict[str, Any]:
        # Tenant scoping is mandatory and centralized here — never bypassed.
        return {**query, "tenant_id": tenant_id}

    async def get(self, tenant_id: str, id: str) -> dict[str, Any] | None:
        return await self._col.find_one(self._scoped(tenant_id, {"_id": id}))

    async def find(self, tenant_id: str, query: dict[str, Any],
                   limit: int = 50) -> list[dict[str, Any]]:
        cursor = self._col.find(self._scoped(tenant_id, query)).limit(limit)
        return [doc async for doc in cursor]

    async def insert(self, tenant_id: str, doc: dict[str, Any]) -> str:
        doc = {**doc, "tenant_id": tenant_id}
        result = await self._col.insert_one(doc)
        return str(result.inserted_id)

    async def update(self, tenant_id: str, id: str, patch: dict[str, Any]) -> None:
        await self._col.update_one(
            self._scoped(tenant_id, {"_id": id}), {"$set": patch}
        )

    async def delete(self, tenant_id: str, id: str) -> None:
        await self._col.delete_one(self._scoped(tenant_id, {"_id": id}))
