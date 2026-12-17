"""Reference builtin tool — demonstrates the Tool contract (§5.4)."""
from __future__ import annotations

import ast
import operator as op

from framework.tools.base import Tool, ToolContext, ToolError, ToolResult

# Safe arithmetic evaluator — no eval(), no names, no calls.
_OPS = {
    ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul,
    ast.Div: op.truediv, ast.Pow: op.pow, ast.USub: op.neg,
    ast.Mod: op.mod,
}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp):
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp):
        return _OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsupported expression")


class CalculatorTool(Tool):
    name = "calculator"
    description = "Evaluate a basic arithmetic expression."
    input_schema = {
        "type": "object",
        "properties": {"expression": {"type": "string"}},
        "required": ["expression"],
    }
    output_schema = {"type": "object", "properties": {"result": {"type": "number"}}}
    required_scopes: list[str] = []
    timeout_s = 5.0
    is_destructive = False

    async def execute(self, args: dict, ctx: ToolContext) -> ToolResult:
        try:
            tree = ast.parse(args["expression"], mode="eval")
            return ToolResult(ok=True, data={"result": _eval(tree.body)})
        except Exception as exc:  # noqa: BLE001 — surface as structured error
            return ToolResult(
                ok=False,
                error=ToolError(code="eval_error", message=str(exc), retryable=False),
            )
