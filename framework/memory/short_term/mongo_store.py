"""MongoDB-backed short-term / operational memory (§5.3). V1 default.

Replaces the Redis-backed store from the original draft: conversation buffer
and session scratchpad live in MongoDB, with session expiry handled by the
TTL index on `sessions.expires_at` (see framework/storage/mongo/client.py).
"""
from __future__ import annotations

from framework.memory.base import Fact, MemoryItem, MemoryStore, Summary, Turn
from framework.storage.mongo.client import get_db


class MongoMemoryStore(MemoryStore):
    """Operational memory on MongoDB. Episodic `recall` delegates to the
    vector store (RAG), which is the only non-Mongo backend in V1."""

    name = "mongo"

    @property
    def _db(self):
        return get_db()

    async def append(self, session_id: str, turn: Turn) -> None:
        await self._db.conversations.update_one(
            {"session_id": session_id},
            {"$push": {"turns": turn.model_dump()}},
            upsert=True,
        )

    async def history(self, session_id: str, limit: int = 20) -> list[Turn]:
        doc = await self._db.conversations.find_one({"session_id": session_id})
        turns = (doc or {}).get("turns", [])[-limit:]
        return [Turn(**t) for t in turns]

    async def upsert_fact(self, user_id: str, fact: Fact) -> None:
        await self._db.users.update_one(
            {"_id": user_id},
            {"$set": {f"facts.{fact.key}": fact.model_dump()}},
            upsert=True,
        )

    async def recall(self, user_id: str, query: str, k: int = 5) -> list[MemoryItem]:
        # Semantic recall is served by the vector store (Phase 2); stub for V1 wiring.
        raise NotImplementedError("episodic recall delegates to the vector store (RAG)")

    async def summarize(self, session_id: str) -> Summary:
        raise NotImplementedError("Phase 1 implementation target (LLM summarizer)")
