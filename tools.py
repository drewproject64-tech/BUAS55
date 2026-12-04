"""Pure, bounded utility functions (no network access)."""
import re
from decimal import Decimal, DecimalException, localcontext

NUMBER = r"[+-]?(?:[0-9]{1,15}(?:\.[0-9]{0,12})?|\.[0-9]{1,12})"
CALC = re.compile(rf"\s*({NUMBER})\s*([+\-*/×÷])\s*({NUMBER})\s*")
CONVERT = re.compile(rf"\s*({NUMBER})\s*([a-z°]+)\s+(?:to|in)\s+([a-z°]+)\s*", re.I)
UNITS = {
    "mm": ("length", "0.001"), "cm": ("length", "0.01"),
    "m": ("length", "1"), "km": ("length", "1000"),
    "in": ("length", "0.0254"), "ft": ("length", "0.3048"),
    "mi": ("length", "1609.344"),
    "mg": ("mass", "0.000001"), "g": ("mass", "0.001"),
    "kg": ("mass", "1"), "oz": ("mass", "0.028349523125"),
    "lb": ("mass", "0.45359237"),
}
ALIASES = {"lbs": "lb", "°c": "c", "°f": "f", "°k": "k",
           "celsius": "c", "fahrenheit": "f", "kelvin": "k"}
TEMPS = {"c", "f", "k"}

def format_number(value):
    if not value.is_finite():
        raise ValueError("Result is not finite.")
    if not value:
        return "0"
    return format(value.normalize(), "f")

def text_stats(text):
    if not text.strip():
        raise ValueError("Please send non-empty text.")
    return (f"Words: {len(text.split())}\n"
            f"Characters: {len(text)}\n"
            f"Characters without whitespace: {sum(not c.isspace() for c in text)}\n"
            f"Lines: {len(text.splitlines())}")

def calculate(text):
    match = CALC.fullmatch(text)
    if not match:
        raise ValueError("Enter two numbers and one operator, e.g. 12 * 5 or 100 / 4.")
    a, op, b = match.groups()
    a, b = Decimal(a), Decimal(b)
    with localcontext() as ctx:
        ctx.prec = 28
        try:
            if op == "+":
                result = a + b
            elif op == "-":
                result = a - b
            elif op in {"*", "×"}:
                result = a * b
            else:
                if not b:
                    raise ValueError("Division by zero is not allowed.")
                result = a / b
            return format_number(result)
        except DecimalException as exc:
            raise ValueError("Calculation is outside the supported range.") from exc

def convert(text):
    match = CONVERT.fullmatch(text)
    if not match:
        raise ValueError("Use a value and two units, e.g. 5 km to m.")
    raw, source, target = match.groups()
    source, target = source.lower(), target.lower()
    source, target = ALIASES.get(source, source), ALIASES.get(target, target)
    value = Decimal(raw)
    with localcontext() as ctx:
        ctx.prec = 28
        if source in TEMPS and target in TEMPS:
            celsius = (value - 32) * 5 / 9 if source == "f" else value - Decimal("273.15") if source == "k" else value
            if celsius < Decimal("-273.15"):
                raise ValueError("Temperature cannot be below absolute zero.")
            result = celsius * 9 / 5 + 32 if target == "f" else celsius + Decimal("273.15") if target == "k" else celsius
            if source == target:
                result = value
        elif source in UNITS and target in UNITS and UNITS[source][0] == UNITS[target][0]:
            result = value * Decimal(UNITS[source][1]) / Decimal(UNITS[target][1])
        else:
            raise ValueError("Choose two supported units of the same measurement type.")
        return f"{format_number(value)} {source} = {format_number(result)} {target}"
