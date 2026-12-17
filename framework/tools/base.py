"""Tool System port (§5.4). Dynamic registration, permissions, validation, errors."""
from __future__ import annotations

from typing import Any, Protocol

from pydantic import BaseModel

from framework.core.types import Principal


class ToolError(BaseModel):
    code: str
    message: str
    retryable: bool = False


class ToolResult(BaseModel):
    ok: bool
    data: Any | None = None
    error: ToolError | None = None


class ToolContext(BaseModel):
    principal: Principal
    session_id: str
    model_config = {"arbitrary_types_allowed": True}


class Tool(Protocol):
    name: str
    description: str
    input_schema: dict          # JSON schema
    output_schema: dict
    required_scopes: list[str]
    timeout_s: float
    is_destructive: bool

    async def execute(self, args: dict, ctx: ToolContext) -> ToolResult: ...


def tool(*, name: str, required_scopes: list[str] | None = None,
         is_destructive: bool = False, timeout_s: float = 30.0):
    """Decorator turning an async function into a registered Tool.

    Input schema is derived from the function signature at registration time.
    """
    def wrap(fn):
        fn._aegis_tool = {
            "name": name,
            "required_scopes": required_scopes or [],
            "is_destructive": is_destructive,
            "timeout_s": timeout_s,
        }
        return fn
    return wrap
