"""Tests for money math - addition, subtraction, multiplication, tax, formatting."""
from __future__ import annotations

from decimal import Decimal

import pytest

from trade_job_log.money import add, format_money, multiply, subtract, tax, to_money


def test_to_money_rounds_to_cents():
    assert to_money("10.005") == Decimal("10.01")
    assert to_money("10.004") == Decimal("10.00")
    assert to_money(10) == Decimal("10.00")
    assert to_money("  42.5  ") == Decimal("42.50")


def test_to_money_rejects_bad_input():
    with pytest.raises(ValueError):
        to_money("abc")
    with pytest.raises(ValueError):
        to_money("")
    with pytest.raises(ValueError):
        to_money(None)


def test_add_sums_amounts():
    assert add("10.00", "5.50", "2.25") == Decimal("17.75")
    assert add() == Decimal("0.00")


def test_subtract():
    assert subtract("10.00", "3.50") == Decimal("6.50")
    assert subtract("5.00", "5.00") == Decimal("0.00")


def test_multiply_handles_quantity():
    assert multiply("85.00", 3) == Decimal("255.00")
    assert multiply("0.10", 3) == Decimal("0.30")
    assert multiply("10.00", "2.5") == Decimal("25.00")


def test_tax_calculates():
    assert tax("100.00", "0.07") == Decimal("7.00")
    assert tax("33.33", "0.07") == Decimal("2.33")
    assert tax("100.00", "0") == Decimal("0.00")


def test_format_money_two_decimals():
    assert format_money("10") == "10.00"
    assert format_money(Decimal("7.5")) == "7.50"
    assert format_money("0.00") == "0.00"
