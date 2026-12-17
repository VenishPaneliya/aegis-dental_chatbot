"""Memory Layer port (§5.3). Short-term, long-term, and episodic memory."""
from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel

from framework.core.types import LLMMessage


class Turn(BaseModel):
    role: str
    content: str


class Fact(BaseModel):
    key: str
    value: str
    source: str = "inferred"


class MemoryItem(BaseModel):
    content: str
    score: float = 0.0
    metadata: dict = {}


class Summary(BaseModel):
    text: str
    covers_turns: int = 0


class MemoryStore(Protocol):
    async def append(self, session_id: str, turn: Turn) -> None: ...
    async def history(self, session_id: str, limit: int = 20) -> list[Turn]: ...
    async def upsert_fact(self, user_id: str, fact: Fact) -> None: ...
    async def recall(self, user_id: str, query: str, k: int = 5) -> list[MemoryItem]: ...
    async def summarize(self, session_id: str) -> Summary: ...


class MemoryView(BaseModel):
    """Assembled, token-budgeted context handed to the agent (§5.3 policy:
    preferences > task state > recent turns > episodic recall)."""
    messages: list[LLMMessage] = []
    facts: list[Fact] = []
    summary: Summary | None = None
