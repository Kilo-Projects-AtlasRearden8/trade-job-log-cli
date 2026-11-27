"""Money math built on Decimal so invoices always add up exactly."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def to_money(value) -> Decimal:
    """Coerce a value to a 2-place Decimal. Raises ValueError on bad input."""
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError) as exc:
        raise ValueError(f"invalid money amount: {value!r}") from exc
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def add(*amounts) -> Decimal:
    """Sum any number of money amounts, quantized to cents."""
    total = Decimal("0.00")
    for amount in amounts:
        total += to_money(amount)
    return total.quantize(CENT, rounding=ROUND_HALF_UP)


def subtract(a, b) -> Decimal:
    """Subtract b from a, quantized to cents."""
    return to_money(a) - to_money(b)


def multiply(amount, qty) -> Decimal:
    """Multiply a money amount by a quantity, quantized to cents."""
    return (to_money(amount) * Decimal(str(qty))).quantize(CENT, rounding=ROUND_HALF_UP)


def tax(amount, rate) -> Decimal:
    """Tax on an amount at a rate (e.g. 0.07 for 7 percent), quantized to cents."""
    return (to_money(amount) * Decimal(str(rate))).quantize(CENT, rounding=ROUND_HALF_UP)


def format_money(amount) -> str:
    """Format a money amount as a two-decimal string."""
    return f"{to_money(amount):.2f}"
