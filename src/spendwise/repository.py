from collections.abc import Generator
from contextlib import contextmanager
from typing import Protocol

from .errors import ExpenseNotFoundError
from .models import Expense


class ExpenseRepository(Protocol):
    def add(self, expense: Expense) -> None: ...

    def get(self, expense_id: str) -> Expense: ...

    def list_all(self) -> list[Expense]: ...

    def update(self, expense: Expense) -> None: ...

    def delete(self, expense_id: str) -> None: ...


class InMemoryExpenseRepository:
    def __init__(self) -> None:  # constructor
        self._items: dict[str, Expense] = {}  # one dict per object

    def add(self, expense: Expense) -> None:
        self._items[expense.id] = expense

    def get(self, expense_id: str) -> Expense:
        if expense_id not in self._items:
            raise ExpenseNotFoundError(expense_id)
        return self._items[expense_id]

    def list_all(self) -> list[Expense]:
        return list(self._items.values())

    def update(self, expense: Expense) -> None:
        self.check_expense_exist(expense_id=expense.id)
        self.add(expense)

    def delete(self, expense_id: str) -> None:
        self.check_expense_exist(expense_id=expense_id)
        del self._items[expense_id]

    def check_expense_exist(self, expense_id: str) -> None:
        if expense_id not in self._items:
            raise ExpenseNotFoundError(expense_id)

    @contextmanager
    def transaction(self) -> Generator[None]:
        snapshot = self._items.copy()
        try:
            yield
        except Exception:
            self._items = snapshot
            raise


def total_spent(repo: ExpenseRepository) -> int:
    list_all = repo.list_all()
    return sum(item.amount for item in list_all)
