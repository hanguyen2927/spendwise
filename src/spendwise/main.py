from datetime import date
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from .budget_models import Budget
from .budget_repository import InMemoryBudgetRepository
from .budget_schemas import BudgetCreate, BudgetResponse
from .errors import (
    BudgetNotFoundError,
    ExpenseNotFoundError,
    InvalidBudgetError,
    InvalidExpenseError,
)
from .models import Category, Expense
from .repository import InMemoryExpenseRepository
from .schemas import ExpenseCreate, ExpenseResponse

app = FastAPI()


def create_repo() -> InMemoryExpenseRepository:
    repo = InMemoryExpenseRepository()
    expense1 = Expense(
        id="E1",
        amount=50_000,
        category=Category.FOOD,
        spent_on=date(2026, 12, 28),
    )
    expense2 = Expense(
        id="E2",
        amount=120_000,
        category=Category.TRANSPORT,
        spent_on=date(2026, 12, 28),
    )
    expense3 = Expense(
        id="E3",
        amount=900_000,
        category=Category.BILLS,
        spent_on=date(2026, 12, 29),
    )
    repo.add(expense1)
    repo.add(expense2)
    repo.add(expense3)
    return repo


def create_budget_repo() -> InMemoryBudgetRepository:
    repo = InMemoryBudgetRepository()
    return repo


repo = create_repo()
budget_repo = create_budget_repo()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/expenses")
def list_expenses(
    category: Category | None = None, min_amount: int = 0
) -> list[ExpenseResponse]:
    all_items = repo.list_all()
    return [
        ExpenseResponse.model_validate(item)
        for item in all_items
        if (item.category == category or category is None) and item.amount >= min_amount
    ]


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: str) -> ExpenseResponse:
    try:
        return ExpenseResponse.model_validate(repo.get(expense_id))
    except ExpenseNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@app.post("/expenses", status_code=201)
def create_expense(expense: ExpenseCreate) -> ExpenseResponse:
    try:
        new_expense = Expense(
            id=str(uuid4()),
            amount=expense.amount,
            category=expense.category,
            spent_on=expense.spent_on,
            note=expense.note,
        )

        repo.add(new_expense)
    except InvalidExpenseError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return ExpenseResponse.model_validate(new_expense)


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: str) -> None:
    try:
        repo.delete(expense_id)
    except ExpenseNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@app.put("/expenses/{expense_id}")
def update_expense(expense_id: str, expense: ExpenseCreate) -> ExpenseResponse:
    try:
        new_expense = Expense(
            id=expense_id,
            amount=expense.amount,
            category=expense.category,
            spent_on=expense.spent_on,
            note=expense.note,
        )

        repo.update(new_expense)

    except InvalidExpenseError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except ExpenseNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    return ExpenseResponse.model_validate(new_expense)


@app.get("/budgets")
def list_budgets(
    category: Category | None = None, min_limit: int = 0
) -> list[BudgetResponse]:
    all_items = budget_repo.list_all()
    return [
        BudgetResponse.model_validate(item)
        for item in all_items
        if (item.category == category or category is None) and item.limit >= min_limit
    ]


@app.get("/budgets/{budget_id}")
def get_budget(budget_id: str) -> BudgetResponse:
    try:
        return BudgetResponse.model_validate(budget_repo.get(budget_id))
    except BudgetNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@app.post("/budgets", status_code=201)
def create_budget(budget: BudgetCreate) -> BudgetResponse:
    try:
        new_budget = Budget(
            id=str(uuid4()),
            limit=budget.limit,
            category=budget.category,
            warn_at=budget.warn_at,
        )

        budget_repo.add(new_budget)
    except InvalidBudgetError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    return BudgetResponse.model_validate(new_budget)


@app.delete("/budgets/{budget_id}", status_code=204)
def delete_budget(budget_id: str) -> None:
    try:
        budget_repo.delete(budget_id)
    except BudgetNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e


@app.put("/budgets/{budget_id}")
def update_budgets(budget_id: str, budget: BudgetCreate) -> BudgetResponse:
    try:
        new_budget = Budget(
            id=budget_id,
            limit=budget.limit,
            category=budget.category,
            warn_at=budget.warn_at,
        )

        budget_repo.update(new_budget)

    except InvalidBudgetError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except BudgetNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    return BudgetResponse.model_validate(new_budget)
