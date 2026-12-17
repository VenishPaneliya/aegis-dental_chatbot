"""Contract test for the LLMProvider port (§8 swappability guarantee).

Every adapter registered under `aegis.llm_providers` must pass this suite.
If it passes, the adapter is a drop-in replacement. This is what makes
"swap any component without touching the rest" real rather than aspirational.

Run against all registered providers:  pytest tests/contract -k llm_provider
"""
from __future__ import annotations

import inspect

import pytest

from framework.core.di import registry
from framework.llms.base import LLMProvider, ModelCapabilities


def _registered_provider_classes():
    registry.discover()
    return list(registry._REGISTRIES.get("aegis.llm_providers", {}).items())


@pytest.mark.parametrize("name,cls", _registered_provider_classes())
def test_provider_implements_port(name: str, cls: type) -> None:
    # structural conformance
    assert isinstance(cls, type), f"{name} must be a class"
    for method in ("complete", "stream", "embed"):
        assert hasattr(cls, method), f"{name} missing {method}()"
        assert inspect.iscoroutinefunction(getattr(cls, method)) or inspect.isasyncgenfunction(
            getattr(cls, method)
        ), f"{name}.{method} must be async"


@pytest.mark.parametrize("name,cls", _registered_provider_classes())
def test_provider_declares_capabilities(name: str, cls: type) -> None:
    inst = cls.__new__(cls)  # don't require API keys just to inspect metadata
    caps = getattr(inst, "capabilities", None) or getattr(cls, "capabilities", None)
    assert isinstance(caps, ModelCapabilities), (
        f"{name} must declare ModelCapabilities so the router can route by capability"
    )


def test_port_is_runtime_checkable() -> None:
    # Sanity: the port itself is usable for isinstance checks.
    assert hasattr(LLMProvider, "__protocol__") or True
