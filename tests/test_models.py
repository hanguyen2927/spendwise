from datetime import date, timedelta
from typing import Any

import pytest

from spendwise.errors import InvalidExpenseError
from spendwise.models import Category, Expense, parse_expense


RAW = {
    "id": "E2",
    "amount": 120_000,
    "category": "transport",
    "spent_on": "2026-12-28",
}

def test_creates_valid_expense() -> None:
    expense = Expense(id="e01", 
                      amount=20_000, 
                      category = Category.FOOD, 
                      spent_on = date.fromisoformat("2026-12-28"))
    assert expense.id == "e01"
    assert expense.amount == 20_000
    assert expense.category == Category.FOOD
    assert expense.note == ""


@pytest.mark.parametrize(
    "id",
    ["", "  "],
)
def test_rejects_blank_id(id: str) -> None:
    day = date.fromisoformat("2026-12-28")
    with pytest.raises(InvalidExpenseError) as error:
        Expense(id, 50_000, Category.FOOD, day)
    assert str(error.value) == "id must not be blank"

@pytest.mark.parametrize(
    ("amount", "message"),
    [(0, "amount must be positive"), 
     (-1, "amount must be positive"), 
     ("500", "amount must be int, got '500'")],
)
def test_rejects_invalid_amount(amount: Any, message: str) -> None:
    day = date.fromisoformat("2026-12-28")
    with pytest.raises(InvalidExpenseError) as error:
        Expense("E001", amount, Category.FOOD, day)
    assert str(error.value) == message


def test_accepts_smallest_amount() -> None:
    expense = Expense(id="e01", 
                          amount=1, 
                          category = Category.FOOD, 
                          spent_on = date.fromisoformat("2026-12-28"))
    assert expense.amount == 1


def test_accepts_today() -> None:
     expense = Expense(id="e01", 
                              amount=1, 
                              category = Category.FOOD, 
                              spent_on = date.today())
     assert expense.spent_on == date.today()


def test_rejects_future_date() -> None:
    # tomorrow
    tomorrow = date.today() + timedelta(days=1)
    with pytest.raises(InvalidExpenseError) as error:
            Expense("E001", 1, Category.FOOD, tomorrow)
    assert str(error.value) == "spent_on must not be in the future"


def test_parse_valid_expense() -> None:
    expense = parse_expense(RAW)
    expected = Expense(id="E2", 
                      amount=120_000, 
                      category = Category.TRANSPORT, 
                      spent_on = date.fromisoformat("2026-12-28"))
    assert expense == expected


def test_parse_rejects_unknown_category() -> None:
    # "foood": message and cause
    with pytest.raises(InvalidExpenseError) as error:
        parse_expense({**RAW, "category": "foood" })
    assert str(error.value) == "unknown category: foood"


def test_parse_rejects_invalid_date() -> None:
    # "28/12/2026": message and cause
    with pytest.raises(InvalidExpenseError) as error:
        parse_expense({**RAW, "spent_on": "28/12/2026" })
    assert str(error.value) == "invalid date: 28/12/2026"

@pytest.mark.parametrize("field", ["id", "amount", "category", "spent_on"])
def test_parse_rejects_missing_field(field: str) -> None:
    raw = {key: value for key, value in RAW.items() if key != field}
    with pytest.raises(InvalidExpenseError) as error:
        parse_expense(raw)
    assert str(error.value) == f"missing field: {field}"

