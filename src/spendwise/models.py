from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any

from .errors import InvalidExpenseError


class Category(Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    BILLS = "bills"


@dataclass(frozen=True)
class Expense:
    id: str
    amount: int
    category: Category
    spent_on: date
    note: str = ""

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise InvalidExpenseError("id must not be blank")
        if not isinstance(self.amount, int):
            raise InvalidExpenseError(f"amount must be int, got {self.amount!r}")
        if self.amount <= 0:
            raise InvalidExpenseError("amount must be positive")
        if self.spent_on > date.today():
            raise InvalidExpenseError("spent_on must not be in the future")


def parse_expense(raw: dict[str, Any]) -> Expense:
    try:
        id = raw["id"]
    except KeyError as e:
        raise InvalidExpenseError("missing field: id") from e 
    
    try:
        amount = raw["amount"]
    except KeyError as e:
        raise InvalidExpenseError("missing field: amount") from e 
    
    raw_note = raw.get("note")
    note = "" if raw_note is None else raw_note
    try:
        category_raw = raw["category"]
        category = Category(category_raw)
    except ValueError as e:
        raise InvalidExpenseError(f"unknown category: {category_raw}") from e
    except KeyError as e:
        raise InvalidExpenseError("missing field: category") from e
    
    try:
        spent_time = raw["spent_on"]
        spent_on = date.fromisoformat(spent_time)
    except ValueError as e:
        raise InvalidExpenseError(f"invalid date: {spent_time}") from e
    except KeyError as e:
        raise InvalidExpenseError("missing field: spent_on") from e
    
    return Expense(
        id=id,
        spent_on=spent_on,
        note=note,
        amount=amount,
        category=category,
    )
