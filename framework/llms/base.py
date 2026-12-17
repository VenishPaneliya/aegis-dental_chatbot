"""LLM Layer port (§5.1). Provider-neutral completion / streaming / embedding."""
from __future__ import annotations

from typing import AsyncIterator, Protocol, runtime_checkable

from pydantic import BaseModel

from framework.core.types import LLMMessage, StreamChunk, ToolCall, Usage


class ModelCapabilities(BaseModel):
    context_window: int
    supports_tools: bool = False
    supports_vision: bool = False
    supports_json: bool = False


class LLMResponse(BaseModel):
    content: str = ""
    tool_calls: list[ToolCall] = []
    finish_reason: str = "stop"
    usage: Usage = Usage()
    model: str = ""


@runtime_checkable
class LLMProvider(Protocol):
    name: str
    capabilities: ModelCapabilities

    async def complete(
        self,
        messages: list[LLMMessage],
        *,
        model: str,
        tools: list[dict] | None = None,
        response_format: dict | None = None,
        temperature: float = 0.7,
        max_tokens: int | None = None,
    ) -> LLMResponse: ...

    async def stream(
        self, messages: list[LLMMessage], *, model: str, **kwargs
    ) -> AsyncIterator[StreamChunk]: ...

    async def embed(self, texts: list[str], *, model: str) -> list[list[float]]: ...
