"""Event System port (§5.11). Pluggable transport; at-least-once via outbox."""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Protocol

from pydantic import BaseModel


class Event(BaseModel):
    id: str
    type: str            # MessageReceived, ToolExecuted, MemoryUpdated, AgentCompleted, ...
    timestamp: str
    tenant_id: str
    trace_id: str | None = None
    version: int = 1
    payload: dict[str, Any] = {}


Handler = Callable[[Event], Awaitable[None]]


class Subscription(BaseModel):
    event_type: str
    model_config = {"arbitrary_types_allowed": True}


class EventBus(Protocol):
    async def publish(self, event: Event) -> None: ...
    def subscribe(self, event_type: str, handler: Handler) -> Subscription: ...


# Canonical event-type constants.
class Events:
    MESSAGE_RECEIVED = "MessageReceived"
    TOOL_EXECUTED = "ToolExecuted"
    MEMORY_UPDATED = "MemoryUpdated"
    AGENT_COMPLETED = "AgentCompleted"
    WORKFLOW_SUSPENDED = "WorkflowSuspended"
    RETRIEVAL_COMPLETED = "RetrievalCompleted"
    ERROR_RAISED = "ErrorRaised"
    BUDGET_EXCEEDED = "BudgetExceeded"
