"""Shared types used across all Aegis modules.

These live in `core` so every module can depend on them without creating
cross-module dependencies. `core` itself must never import from sibling
modules (enforced by import-linter; see pyproject.toml).
"""
from __future__ import annotations

from typing import Any, Literal, TypedDict

from pydantic import BaseModel

Role = Literal["system", "user", "assistant", "tool"]


class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any]


class LLMMessage(TypedDict, total=False):
    role: Role
    content: str
    tool_calls: list[ToolCall] | None
    tool_call_id: str | None


class StreamChunk(BaseModel):
    delta: str = ""
    tool_call: ToolCall | None = None
    finish_reason: str | None = None


class Principal(BaseModel):
    """Authenticated caller — threaded through the whole request for RBAC."""
    user_id: str
    tenant_id: str
    roles: list[str] = []
    scopes: list[str] = []
