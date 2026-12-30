from dataclasses import replace
from datetime import date

import pytest

from spendwise.errors import ExpenseNotFoundError, InvalidExpenseError
from spendwise.models import Category, Expense
from spendwise.repository import InMemoryExpenseRepository, total_spent

DAY = date(2026, 12, 28)

@pytest.fixture
def repo() -> InMemoryExpenseRepository:
    return InMemoryExpenseRepository()


def test_get_returns_added_expense(repo: InMemoryExpenseRepository) -> None:
    expense = Expense(id="e01", 
                          amount=20_000, 
                          category = Category.FOOD, 
                          spent_on = date.fromisoformat("2026-12-28"))
    repo.add(expense)
    assert expense == repo.get("e01")


def test_get_unknown_id_raises_not_found(repo: InMemoryExpenseRepository) -> None:
    # "E9": exact message, and error.value.expense_id
    with pytest.raises(ExpenseNotFoundError) as error:
        repo.get("E9")
    assert str(error.value) == f"Expense {"E9"} not found"


def test_total_spent_sums_all_expenses(repo: InMemoryExpenseRepository) -> None:
    # two expenses with different amounts
    expense1 = Expense(id="e01", 
                              amount=20_000, 
                              category = Category.FOOD, 
                              spent_on = date.fromisoformat("2026-12-28"))
    expense2 = replace(expense1, amount = 30_000, id = "e02")
    repo.add(expense1)
    repo.add(expense2)
    result = total_spent(repo)
    assert result == 50_000
    


def test_total_spent_is_zero_when_empty(repo: InMemoryExpenseRepository) -> None:
    assert total_spent(repo) == 0


def test_transaction_saves_on_success(repo: InMemoryExpenseRepository) -> None:
    # add inside "with repo.transaction():", then check after the block
    expense1 = Expense(id="e01", 
                                  amount=20_000, 
                                  category = Category.FOOD, 
                                  spent_on = date.fromisoformat("2026-12-28"))
    with repo.transaction():
        repo.add(expense1)
    assert len(repo.list_all()) == 1


def test_transaction_rolls_back_on_error(repo: InMemoryExpenseRepository) -> None:
    expense1 = Expense(id="e01", 
                                      amount=20_000, 
                                      category = Category.FOOD, 
                                      spent_on = date.fromisoformat("2026-12-28"))
    repo.add(expense1)
    with pytest.raises(InvalidExpenseError):
        with repo.transaction():
            expense4 = replace(expense1, amount = 30_000, id = "e04")
            repo.add(expense4)
            expense5 = replace(expense1, amount = -30_000, id = "e05")
            repo.add(expense5)
    assert len(repo.list_all()) == 1