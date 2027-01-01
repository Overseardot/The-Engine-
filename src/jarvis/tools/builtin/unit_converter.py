"""Deterministic unit conversion tool.

Factor-based categories convert through a base unit. Temperature uses
affine conversion through kelvin. Everything runs locally with no data
files or network. See ``unit_converter.spec.md``.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from ..base import Tool, ToolContext
from ..types import ToolExecutionResult

# Each factor is the size of one unit in the category's base unit.
_FACTOR_UNITS: Dict[str, Dict[str, float]] = {
    "length": {
        "m": 1.0, "meter": 1.0, "metre": 1.0, "meters": 1.0, "metres": 1.0,
        "km": 1000.0, "kilometer": 1000.0, "kilometre": 1000.0,
        "kilometers": 1000.0, "kilometres": 1000.0,
        "cm": 0.01, "centimeter": 0.01, "centimetre": 0.01,
        "mm": 0.001, "millimeter": 0.001, "millimetre": 0.001,
        "mile": 1609.344, "miles": 1609.344, "mi": 1609.344,
        "yard": 0.9144, "yards": 0.9144, "yd": 0.9144,
        "foot": 0.3048, "feet": 0.3048, "ft": 0.3048,
        "inch": 0.0254, "inches": 0.0254, "in": 0.0254,
        "nmi": 1852.0, "nautical mile": 1852.0,
    },
    "mass": {
        "kg": 1.0, "kilogram": 1.0, "kilograms": 1.0,
        "g": 0.001, "gram": 0.001, "grams": 0.001,
        "mg": 0.000001, "milligram": 0.000001,
        "tonne": 1000.0, "tonnes": 1000.0, "metric ton": 1000.0,
        "lb": 0.45359237, "lbs": 0.45359237, "pound": 0.45359237,
        "pounds": 0.45359237,
        "oz": 0.028349523125, "ounce": 0.028349523125, "ounces": 0.028349523125,
        "stone": 6.35029318, "st": 6.35029318,
    },
    "time": {
        "s": 1.0, "sec": 1.0, "second": 1.0, "seconds": 1.0,
        "min": 60.0, "minute": 60.0, "minutes": 60.0,
        "h": 3600.0, "hr": 3600.0, "hour": 3600.0, "hours": 3600.0,
        "day": 86400.0, "days": 86400.0,
        "week": 604800.0, "weeks": 604800.0,
    },
    "speed": {
        "m/s": 1.0, "mps": 1.0,
        "km/h": 1000.0 / 3600.0, "kmh": 1000.0 / 3600.0, "kph": 1000.0 / 3600.0,
        "mph": 1609.344 / 3600.0,
        "knot": 1852.0 / 3600.0, "knots": 1852.0 / 3600.0, "kn": 1852.0 / 3600.0,
    },
    "volume": {
        "l": 1.0, "litre": 1.0, "litres": 1.0, "liter": 1.0, "liters": 1.0,
        "ml": 0.001, "millilitre": 0.001, "milliliter": 0.001,
        "m3": 1000.0, "cubic metre": 1000.0, "cubic meter": 1000.0,
        "gallon": 3.785411784, "gallons": 3.785411784, "gal": 3.785411784,
        "quart": 0.946352946, "quarts": 0.946352946,
        "pint": 0.473176473, "pints": 0.473176473,
        "cup": 0.24, "cups": 0.24,
        "floz": 0.0295735295625, "fluid ounce": 0.0295735295625,
        "tablespoon": 0.01478676478125, "tbsp": 0.01478676478125,
        "teaspoon": 0.00492892159375, "tsp": 0.00492892159375,
    },
    "data": {
        "b": 1.0, "byte": 1.0, "bytes": 1.0,
        "bit": 0.125, "bits": 0.125,
        "kb": 1024.0, "kilobyte": 1024.0, "kilobytes": 1024.0,
        "mb": 1024.0 ** 2, "megabyte": 1024.0 ** 2, "megabytes": 1024.0 ** 2,
        "gb": 1024.0 ** 3, "gigabyte": 1024.0 ** 3, "gigabytes": 1024.0 ** 3,
        "tb": 1024.0 ** 4, "terabyte": 1024.0 ** 4, "terabytes": 1024.0 ** 4,
    },
}

_TEMPERATURE_UNITS = {
    "c": "C", "celsius": "C", "centigrade": "C", "°c": "C",
    "f": "F", "fahrenheit": "F", "°f": "F",
    "k": "K", "kelvin": "K",
}

# Flatten factor units into a lookup while remembering the category.
_UNIT_INDEX: Dict[str, tuple[str, float]] = {}
for _category, _units in _FACTOR_UNITS.items():
    for _name, _factor in _units.items():
        _UNIT_INDEX[_name] = (_category, _factor)


def _normalise(unit: Any) -> str:
    return str(unit or "").strip().lower().replace("°", "").replace("degrees", "").strip()


def _to_kelvin(value: float, unit: str) -> float:
    if unit == "C":
        return value + 273.15
    if unit == "F":
        return (value - 32.0) * 5.0 / 9.0 + 273.15
    return value


def _from_kelvin(value: float, unit: str) -> float:
    if unit == "C":
        return value - 273.15
    if unit == "F":
        return (value - 273.15) * 9.0 / 5.0 + 32.0
    return value


def _format_number(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.6g}"


def convert_units(value: float, source_unit: str, target_unit: str) -> float:
    """Convert ``value`` between two units in the same category."""
    try:
        amount = float(value)
    except (TypeError, ValueError):
        raise ValueError("value must be numeric")

    source_key = _normalise(source_unit)
    target_key = _normalise(target_unit)
    if not source_key or not target_key:
        raise ValueError("both source and target units are required")

    source_temp = _TEMPERATURE_UNITS.get(source_key)
    target_temp = _TEMPERATURE_UNITS.get(target_key)
    if source_temp or target_temp:
        if not source_temp or not target_temp:
            raise ValueError("temperature units cannot convert to other categories")
        kelvin = _to_kelvin(amount, source_temp)
        return _from_kelvin(kelvin, target_temp)

    source = _UNIT_INDEX.get(source_key)
    target = _UNIT_INDEX.get(target_key)
    if source is None:
        raise ValueError(f"unknown source unit: {source_unit}")
    if target is None:
        raise ValueError(f"unknown target unit: {target_unit}")
    source_category, source_factor = source
    target_category, target_factor = target
    if source_category != target_category:
        raise ValueError(
            f"cannot convert {source_category} unit '{source_unit}' "
            f"to {target_category} unit '{target_unit}'"
        )

    base_value = amount * source_factor
    return base_value / target_factor


class UnitConverterTool(Tool):
    """Convert measurements between common units."""

    @property
    def name(self) -> str:
        return "unitConvert"

    @property
    def description(self) -> str:
        return (
            "Convert a numeric measurement between units of length, mass, time, "
            "speed, volume, data size or temperature. Provide the numeric value "
            "and the source and target unit names or symbols."
        )

    @property
    def inputSchema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "value": {"type": "number", "description": "The numeric measurement to convert."},
                "from_unit": {"type": "string", "description": "The unit to convert from, for example 'km', 'lb', 'C', 'GB'."},
                "to_unit": {"type": "string", "description": "The unit to convert to, for example 'mile', 'kg', 'F', 'MB'."},
            },
            "required": ["value", "from_unit", "to_unit"],
        }

    def run(self, args: Optional[Dict[str, Any]], context: ToolContext) -> ToolExecutionResult:
        args = args or {}
        try:
            result = convert_units(
                args.get("value"),
                args.get("from_unit"),
                args.get("to_unit"),
            )
        except ValueError as exc:
            return ToolExecutionResult(
                success=False,
                reply_text=None,
                error_message=(
                    "Unit conversion failed. Check the numeric value and that both "
                    f"units belong to the same category. Details: {exc}"
                ),
            )

        rendered = _format_number(result)
        return ToolExecutionResult(
            success=True,
            reply_text=(
                f"{_format_number(float(args.get('value')))} "
                f"{args.get('from_unit')} = {rendered} {args.get('to_unit')}"
            ),
        )
