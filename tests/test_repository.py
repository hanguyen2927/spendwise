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


@pytest.fixture
def expense() -> Expense:
    return Expense(id="e01", amount=20_000, category=Category.FOOD, spent_on=DAY)


def test_get_returns_added_expense(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    repo.add(expense)
    assert expense == repo.get("e01")


def test_get_unknown_id_raises_not_found(repo: InMemoryExpenseRepository) -> None:
    # "E9": exact message, and error.value.expense_id
    with pytest.raises(ExpenseNotFoundError) as error:
        repo.get("E9")
    assert str(error.value) == "Expense E9 not found"
    assert error.value.expense_id == "E9"


def test_total_spent_sums_all_expenses(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    # two expenses with different amounts
    expense2 = replace(expense, amount=30_000, id="e02")
    repo.add(expense)
    repo.add(expense2)
    result = total_spent(repo)
    assert result == 50_000


def test_total_spent_is_zero_when_empty(repo: InMemoryExpenseRepository) -> None:
    assert total_spent(repo) == 0


def test_transaction_saves_on_success(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    # add inside "with repo.transaction():", then check after the block
    with repo.transaction():
        repo.add(expense)
    assert len(repo.list_all()) == 1


def test_transaction_rolls_back_on_error(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    repo.add(expense)
    with pytest.raises(InvalidExpenseError):
        with repo.transaction():
            expense4 = replace(expense, amount=30_000, id="e04")
            repo.add(expense4)
            replace(expense, amount=-30_000, id="e05")
    assert len(repo.list_all()) == 1
    assert repo.list_all()[0].id == "e01"


def test_update_replaces_expense(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    # add expense, update it with replace(expense, amount=...)
    # get("e01") returns the new expense, and list_all() still has 1 item
    repo.add(expense)
    repo.update(replace(expense, amount=1234))
    updated_item = repo.get("e01")
    assert len(repo.list_all()) == 1
    assert updated_item.id == "e01"
    assert updated_item.amount == 1234


def test_update_unknown_id_raises_not_found(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    # update without add: exact message
    with pytest.raises(ExpenseNotFoundError) as error:
        repo.update(expense)
    assert str(error.value) == "Expense e01 not found"
    assert error.value.expense_id == "e01"


def test_delete_removes_expense(
    repo: InMemoryExpenseRepository, expense: Expense
) -> None:
    # add, delete, then list_all() is []
    repo.add(expense)
    repo.delete("e01")
    assert len(repo.list_all()) == 0


def test_delete_unknown_id_raises_not_found(repo: InMemoryExpenseRepository) -> None:
    # "E9": exact message
    # update without add: exact message
    with pytest.raises(ExpenseNotFoundError) as error:
        repo.delete("E9")
    assert str(error.value) == "Expense E9 not found"
    assert error.value.expense_id == "E9"
