# Calculator tool

`calculator` evaluates one arithmetic expression deterministically so small
models do not have to perform arithmetic themselves. It is a built-in tool
with no network, filesystem or process access.

## Input

A single required string property `expression`. The expression is capped at
500 characters.

## Accepted grammar

The evaluator parses the expression with `ast.parse(mode="eval")` and walks
only an arithmetic allow-list:

- Numeric integer and float constants.
- Binary operators `+ - * / // % **`.
- Unary `+` and `-`.
- Parentheses through the expression tree.
- Constants `pi` and `e`.
- Functions `sqrt`, `abs`, `round`, `floor`, `ceil`, `sin`, `cos`, `tan`,
  `log`, `log10`, `exp`, `min`, `max` and `pow`, called by bare name only.

Every other node is rejected, including names other than the two constants,
attributes, imports, lambdas, comprehensions, containers, conditionals,
assignments and keyword arguments. Evaluation never calls `eval`, `exec` or
`compile` on the input.

## Bounds and failure

- The absolute value of a power exponent is capped at 10,000.
- Division by zero returns a failed tool result with a clear message.
- Parse and evaluation errors return a failed tool result describing the
  constraint without exposing internals.

## Output

A successful result returns the raw expression and its formatted value, for
example `(120 * 0.8) + 5 = 101`. Integer-valued floats render without a
decimal point; other floats use 12 significant digits to suppress binary
noise. The reply model owns any conversational phrasing.
