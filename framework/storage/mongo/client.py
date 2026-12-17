"""MongoDB connection + index setup for the V1 primary operational store.

Single source of the Motor client. Index creation is idempotent and runs at
startup (no migration tooling needed in V1 — see §5.10).
"""
from __future__ import annotations

import os

try:
    from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
except ImportError:  # motor is a core dep; guard keeps imports inspectable without it
    AsyncIOMotorClient = AsyncIOMotorDatabase = object  # type: ignore


_client: "AsyncIOMotorClient | None" = None


def get_db() -> "AsyncIOMotorDatabase":
    global _client
    if _client is None:
        uri = os.environ.get("AEGIS_MONGODB_URI", "mongodb://localhost:27017")
        _client = AsyncIOMotorClient(uri)
    db_name = os.environ.get("AEGIS_MONGODB_DB", "aegis")
    return _client[db_name]


async def ensure_indexes() -> None:
    """Create the indexes described in §5.10. Idempotent; call at startup."""
    db = get_db()
    await db.conversations.create_index([("session_id", 1), ("tenant_id", 1)])
    await db.conversations.create_index([("updated_at", -1)])
    # TTL index: MongoDB auto-evicts expired sessions (replaces a Redis cache).
    await db.sessions.create_index("expires_at", expireAfterSeconds=0)
    await db.sessions.create_index([("session_id", 1)])
    await db.users.create_index([("tenant_id", 1)])
    await db.workflow_state.create_index([("run_id", 1)])
    await db.projects.create_index([("project_id", 1), ("tenant_id", 1)])
    await db.business_records.create_index([("tenant_id", 1), ("type", 1)])
    await db.resources.create_index([("project_id", 1), ("status", 1)])
