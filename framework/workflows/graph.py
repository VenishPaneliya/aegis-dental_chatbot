"""Workflow Engine port (§5.7). Explicit, inspectable, resumable state graph.

Multi-agent topologies run on top of this — agents are nodes, so control flow
stays explicit and serializable rather than emergent.
"""
from __future__ import annotations

from typing import Any, Awaitable, Callable, Protocol

from pydantic import BaseModel


class NodeExecution(BaseModel):
    node: str
    output: dict[str, Any] = {}


class WorkflowState(BaseModel):
    data: dict[str, Any] = {}
    history: list[NodeExecution] = []


class RunContext(BaseModel):
    run_id: str
    tenant_id: str
    model_config = {"arbitrary_types_allowed": True}


class Node(Protocol):
    name: str
    async def run(self, state: WorkflowState, ctx: RunContext) -> dict[str, Any]: ...


# A conditional edge: predicate over state -> target node name.
Predicate = Callable[[WorkflowState], bool]


class Edge(BaseModel):
    source: str
    target: str
    when: str | None = None      # named predicate; None = unconditional
    model_config = {"arbitrary_types_allowed": True}


class Workflow(Protocol):
    nodes: dict[str, Node]
    edges: list[Edge]

    async def execute(self, init: WorkflowState) -> WorkflowState:
        """Run from the entry node; checkpoint each transition for resume."""
        ...

    async def resume(self, run_id: str, token: str, payload: dict) -> WorkflowState:
        """Resume a suspended (e.g. human-in-the-loop) run from its checkpoint."""
        ...


# Builder helper signature — fluent or YAML-graph construction (§5.7).
WorkflowBuilder = Callable[..., Awaitable[Workflow]]
