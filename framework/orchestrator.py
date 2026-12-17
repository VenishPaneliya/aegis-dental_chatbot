"""Composition root (§6). Reads a bot definition and assembles the object graph.

This is the only place that "knows" how the pieces fit together. Everything
else depends on ports, not concrete components.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel

from framework.core.di import registry


class BotDefinition(BaseModel):
    """Declarative bot config — see bots/*.yaml. A chatbot is config, not code."""
    name: str
    description: str = ""
    llm: dict[str, Any]
    memory: dict[str, Any] = {}
    tools: list[str] = []
    rag: dict[str, Any] | None = None
    agent: str = "single"
    workflow: str | None = None
    system_prompt: str | None = None

    @classmethod
    def from_yaml(cls, path: str | Path) -> "BotDefinition":
        return cls(**yaml.safe_load(Path(path).read_text(encoding="utf-8")))


class Orchestrator:
    """Builds a runnable bot from its definition and dispatches messages."""

    def __init__(self, definition: BotDefinition) -> None:
        self.definition = definition
        registry.discover()

        self.llm = registry.resolve(
            "aegis.llm_providers", definition.llm["provider"]
        )
        self.tools = [registry.resolve("aegis.tools", name) for name in definition.tools]
        self.agent = registry.resolve("aegis.agents", definition.agent)
        # memory / rag / vector stores resolved similarly from definition.*

    async def dispatch(self, session_id: str, tenant_id: str, message: str):
        """Entry point used by the API layer (see framework/api/main.py).

        Full lifecycle in FRAMEWORK_DESIGN.md §7:
          auth -> resolve -> memory load -> agent -> (rag) -> prompt ->
          llm (+tool loop) -> stream out -> persist -> events -> observability.
        """
        raise NotImplementedError("Phase 1 implementation target")
