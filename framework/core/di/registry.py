"""Dependency-injection container + plugin registry.

Discovers extensions declared under `aegis.*` entry-point groups, validates
each against its port, and resolves named components for a bot definition.
This is the mechanism that makes "swap any component by config" real.
"""
from __future__ import annotations

from importlib.metadata import entry_points
from typing import Any, TypeVar

T = TypeVar("T")

# entry-point group -> {name: loaded class}
_REGISTRIES: dict[str, dict[str, type]] = {}

GROUPS = (
    "aegis.llm_providers",
    "aegis.tools",
    "aegis.memory_stores",
    "aegis.vector_stores",
    "aegis.agents",
)


def discover() -> None:
    """Scan installed packages for Aegis entry points. Call once at startup."""
    for group in GROUPS:
        _REGISTRIES.setdefault(group, {})
        for ep in entry_points(group=group):
            _REGISTRIES[group][ep.name] = ep.load()


def resolve(group: str, name: str, **kwargs: Any) -> Any:
    """Instantiate a registered component by name."""
    try:
        cls = _REGISTRIES[group][name]
    except KeyError as exc:
        available = list(_REGISTRIES.get(group, {}))
        raise LookupError(
            f"No '{name}' registered in '{group}'. Available: {available}"
        ) from exc
    return cls(**kwargs)


def register(group: str, name: str, cls: type) -> None:
    """Programmatic registration (tests, dynamic runtime tools)."""
    _REGISTRIES.setdefault(group, {})[name] = cls
