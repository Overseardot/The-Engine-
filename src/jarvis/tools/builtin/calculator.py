"""Deterministic calculator tool.

The evaluator walks Python's AST for a tiny arithmetic grammar instead of
calling ``eval``. It accepts numbers, arithmetic operators, parentheses, a
small allow-list of math functions and two constants. See
``calculator.spec.md``.
"""

from __future__ import annotations

import ast
import math
import operator
from typing import Any, Dict, Optional

from ..base import Tool, ToolContext
from ..types import ToolExecutionResult

_MAX_EXPRESSION_CHARS = 500
_MAX_EXPONENT = 10_000

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_ALLOWED_FUNCTIONS = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "floor": math.floor,
    "ceil": math.ceil,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "min": min,
    "max": max,
    "pow": pow,
}

_CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def format_number(value: Any) -> str:
    """Render a numeric result without floating-point noise."""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if math.isfinite(value) and abs(value) < 1e16 and value.is_integer():
            return str(int(value))
        return f"{value:.12g}"
    return str(value)


def _evaluate_node(node: ast.AST) -> Any:
    if isinstance(node, ast.Expression):
        return _evaluate_node(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ValueError("only numeric literals are allowed")

    if isinstance(node, ast.BinOp):
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)
        operator_fn = _BINARY_OPERATORS.get(type(node.op))
        if operator_fn is None:
            raise ValueError("unsupported operator")
        if isinstance(node.op, ast.Pow):
            try:
                exponent = float(right)
            except (TypeError, ValueError):
                raise ValueError("invalid exponent")
            if abs(exponent) > _MAX_EXPONENT:
                raise ValueError("exponent is too large")
        return operator_fn(left, right)

    if isinstance(node, ast.UnaryOp):
        operand = _evaluate_node(node.operand)
        operator_fn = _UNARY_OPERATORS.get(type(node.op))
        if operator_fn is None:
            raise ValueError("unsupported unary operator")
        return operator_fn(operand)

    if isinstance(node, ast.Name):
        if node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        raise ValueError(f"unknown name: {node.id}")

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("only named math functions are allowed")
        function = _ALLOWED_FUNCTIONS.get(node.func.id)
        if function is None:
            raise ValueError(f"unknown function: {node.func.id}")
        args = [_evaluate_node(arg) for arg in node.args]
        if node.keywords:
            raise ValueError("keyword arguments are not supported")
        return function(*args)

    raise ValueError("expression contains unsupported syntax")


def evaluate_expression(expression: str) -> Any:
    """Parse and evaluate one arithmetic expression safely."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("expression must be a non-empty string")
    if len(expression) > _MAX_EXPRESSION_CHARS:
        raise ValueError("expression is too long")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValueError("invalid arithmetic expression") from exc
    return _evaluate_node(tree)


class CalculatorTool(Tool):
    """Evaluate arithmetic expressions deterministically."""

    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return (
            "Evaluate a mathematical expression exactly. Use this for arithmetic, "
            "percentages, powers, roots, rounding and trigonometry instead of "
            "calculating mentally. Supports + - * / // % **, parentheses, the "
            "constants pi and e, and the functions sqrt, abs, round, floor, ceil, "
            "sin, cos, tan, log, log10, exp, min, max and pow."
        )

    @property
    def inputSchema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The arithmetic expression to evaluate, for example '(120 * 0.8) + 5'.",
                }
            },
            "required": ["expression"],
        }

    def run(self, args: Optional[Dict[str, Any]], context: ToolContext) -> ToolExecutionResult:
        expression = (args or {}).get("expression")
        if not isinstance(expression, str) or not expression.strip():
            return ToolExecutionResult(
                success=False,
                reply_text=None,
                error_message="The calculator needs a non-empty 'expression' string.",
            )
        try:
            value = evaluate_expression(expression)
        except ZeroDivisionError:
            return ToolExecutionResult(
                success=False,
                reply_text=None,
                error_message="Cannot divide by zero.",
            )
        except (ValueError, OverflowError) as exc:
            return ToolExecutionResult(
                success=False,
                reply_text=None,
                error_message=(
                    "Could not evaluate that expression. Use numbers, + - * / // % **, "
                    "parentheses and the listed math functions only. "
                    f"Details: {exc}"
                ),
            )

        rendered = format_number(value)
        return ToolExecutionResult(
            success=True,
            reply_text=f"{expression.strip()} = {rendered}",
        )
