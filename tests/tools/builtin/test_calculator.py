"""Behaviour tests for the deterministic calculator tool."""

from __future__ import annotations

import pytest

from jarvis.tools.builtin.calculator import (
    CalculatorTool,
    evaluate_expression,
    format_number,
)


pytestmark = [pytest.mark.unit]


@pytest.mark.parametrize(
    "expression,expected",
    [
        ("2 + 3", 5),
        ("10 - 4", 6),
        ("6 * 7", 42),
        ("8 / 2", 4),
        ("7 // 2", 3),
        ("7 % 3", 1),
        ("2 ** 10", 1024),
        ("2 + 3 * 4", 14),
        ("(2 + 3) * 4", 20),
        ("-5 + 2", -3),
        ("sqrt(16)", 4),
        ("floor(3.9)", 3),
        ("ceil(3.1)", 4),
        ("abs(-9)", 9),
        ("round(3.14159, 2)", 3.14),
        ("min(4, 1, 9)", 1),
        ("max(4, 1, 9)", 9),
    ],
)
def test_evaluate_supported_expressions(expression, expected):
    assert evaluate_expression(expression) == pytest.approx(expected)


def test_constants_are_available():
    assert evaluate_expression("pi") == pytest.approx(3.141592653589793)
    assert evaluate_expression("e") == pytest.approx(2.718281828459045)


@pytest.mark.parametrize(
    "expression",
    [
        "__import__('os')",
        "open('secret.txt')",
        "math.sqrt(4)",
        "sqrt.__class__",
        "a + 1",
        "lambda: 1",
        "[1, 2, 3]",
        "{'a': 1}",
        "1 if True else 2",
        "x = 1",
    ],
)
def test_evaluate_rejects_non_arithmetic_syntax(expression):
    with pytest.raises(ValueError):
        evaluate_expression(expression)


def test_evaluate_rejects_huge_exponents():
    with pytest.raises(ValueError):
        evaluate_expression("2 ** 1000000")


def test_evaluate_rejects_overlong_expressions():
    with pytest.raises(ValueError):
        evaluate_expression("1+" * 1000)


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate_expression("1 / 0")


def test_format_number_trims_float_noise():
    assert format_number(4.0) == "4"
    assert format_number(3.5) == "3.5"
    assert format_number(1 / 3) == "0.333333333333"


def test_tool_returns_result_for_valid_expression():
    tool = CalculatorTool()
    assert tool.name == "calculator"
    result = tool.run({"expression": "6 * 7"}, context=None)
    assert result.success is True
    assert "42" in result.reply_text


def test_tool_returns_failure_for_invalid_expression():
    tool = CalculatorTool()
    result = tool.run({"expression": "open('x')"}, context=None)
    assert result.success is False
    assert result.error_message


def test_tool_requires_expression():
    tool = CalculatorTool()
    result = tool.run({}, context=None)
    assert result.success is False
