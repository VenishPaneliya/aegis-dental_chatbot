"""Vector store + retriever ports (§5.6). Adapters: chroma, qdrant, pinecone, weaviate."""
from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel


class VectorItem(BaseModel):
    id: str
    vector: list[float]
    text: str
    metadata: dict = {}


class Match(BaseModel):
    id: str
    text: str
    score: float
    metadata: dict = {}


class Chunk(BaseModel):
    text: str
    score: float = 0.0
    source: str = ""
    metadata: dict = {}


class VectorStore(Protocol):
    async def upsert(self, namespace: str, items: list[VectorItem]) -> None: ...
    async def query(
        self, namespace: str, vector: list[float], k: int = 5,
        filter: dict | None = None,
    ) -> list[Match]: ...
    async def delete(self, namespace: str, ids: list[str]) -> None: ...


class Retriever(Protocol):
    """Hybrid/dense/sparse retrieval + optional rerank, returning cited chunks."""
    async def retrieve(self, query: str, k: int = 5, filters: dict | None = None) -> list[Chunk]: ...
