"""Behaviour tests for the deterministic unit converter tool."""

from __future__ import annotations

import pytest

from jarvis.tools.builtin.unit_converter import (
    UnitConverterTool,
    convert_units,
)


pytestmark = [pytest.mark.unit]


@pytest.mark.parametrize(
    "value,source,target,expected",
    [
        (1, "km", "m", 1000),
        (1, "mile", "km", 1.609344),
        (1, "inch", "cm", 2.54),
        (1, "kg", "g", 1000),
        (1, "lb", "oz", 16),
        (2, "hour", "minute", 120),
        (1, "day", "hour", 24),
        (100, "km/h", "m/s", 27.7778),
        (1, "GB", "MB", 1024),
        (1, "litre", "ml", 1000),
        (1, "stone", "kg", 6.35029318),
    ],
)
def test_factor_conversions(value, source, target, expected):
    assert convert_units(value, source, target) == pytest.approx(expected, rel=1e-4)


@pytest.mark.parametrize(
    "value,source,target,expected",
    [
        (0, "C", "F", 32),
        (100, "C", "F", 212),
        (32, "F", "C", 0),
        (212, "F", "C", 100),
        (0, "C", "K", 273.15),
        (300, "K", "C", 26.85),
    ],
)
def test_temperature_conversions(value, source, target, expected):
    assert convert_units(value, source, target) == pytest.approx(expected, abs=0.01)


def test_unit_names_are_case_and_symbol_insensitive():
    assert convert_units(1, "KM", "METRE") == 1000
    assert convert_units(1, "°C", "°F") == pytest.approx(33.8, abs=0.01)


def test_unknown_unit_raises():
    with pytest.raises(ValueError):
        convert_units(1, "furlong", "m")


def test_cross_category_conversion_raises():
    with pytest.raises(ValueError):
        convert_units(1, "kg", "metre")


def test_tool_success_and_failure():
    tool = UnitConverterTool()
    assert tool.name == "unitConvert"

    ok = tool.run({"value": 5, "from_unit": "km", "to_unit": "m"}, context=None)
    assert ok.success is True
    assert "5000" in ok.reply_text

    bad = tool.run({"value": 1, "from_unit": "kg", "to_unit": "litre"}, context=None)
    assert bad.success is False
    assert bad.error_message


def test_tool_requires_numeric_value():
    tool = UnitConverterTool()
    result = tool.run(
        {"value": "lots", "from_unit": "m", "to_unit": "cm"}, context=None
    )
    assert result.success is False
