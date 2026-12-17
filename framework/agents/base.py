"""Agent Layer port (§5.2)."""
from __future__ import annotations

from typing import Any, AsyncIterator, Protocol

from pydantic import BaseModel

from framework.core.types import LLMMessage, Usage


class AgentAction(BaseModel):
    kind: str            # "llm_call" | "tool_call" | "handoff" | "respond"
    detail: dict[str, Any] = {}


class AgentHandoff(BaseModel):
    target_agent: str
    reason: str = ""


class AgentContext(BaseModel):
    session_id: str
    tenant_id: str
    messages: list[LLMMessage] = []
    metadata: dict[str, Any] = {}
    # memory / tools / rag are injected as live objects, not serialized
    model_config = {"arbitrary_types_allowed": True}


class AgentResult(BaseModel):
    output: str
    actions: list[AgentAction] = []
    handoff: AgentHandoff | None = None
    usage: Usage = Usage()


class AgentEvent(BaseModel):
    type: str            # "token" | "tool_start" | "tool_end" | "done"
    data: dict[str, Any] = {}


class Agent(Protocol):
    name: str

    async def run(self, ctx: AgentContext) -> AgentResult: ...

    def stream(self, ctx: AgentContext) -> AsyncIterator[AgentEvent]: ...
