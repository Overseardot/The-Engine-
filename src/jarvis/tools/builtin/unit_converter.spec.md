# Unit converter tool

`unitConvert` converts one numeric measurement between common units. It is
deterministic, local and has no network or file access.

## Input

Required properties:

- `value`: number.
- `from_unit`: source unit name or symbol.
- `to_unit`: target unit name or symbol.

Unit matching is case-insensitive, trims whitespace and ignores the degree
symbol and the word "degrees".

## Categories

Factor-based categories convert through a base unit:

- **Length:** metres, kilometres, centimetres, millimetres, miles, yards,
  feet, inches and nautical miles.
- **Mass:** kilograms, grams, milligrams, tonnes, pounds, ounces and stone.
- **Time:** seconds, minutes, hours, days and weeks.
- **Speed:** metres per second, kilometres per hour, miles per hour and knots.
- **Volume:** litres, millilitres, cubic metres, US gallons, quarts, pints,
  cups, fluid ounces, tablespoons and teaspoons.
- **Data:** bits, bytes and binary KB/MB/GB/TB (1024-based).

Temperature is affine and converts through kelvin for Celsius, Fahrenheit and
Kelvin.

## Rules

- The source and target must resolve to units in the same category.
  Temperature only converts to temperature.
- Unknown units, non-numeric values, missing units and cross-category
  conversions raise a `ValueError` internally and return a failed tool result
  with an explanatory message.
- Results are formatted with up to six significant digits and integer results
  render without a decimal point.

## Output

A successful result returns the raw conversion line, for example
`5 km = 5000 m`. The reply model owns conversational phrasing.
