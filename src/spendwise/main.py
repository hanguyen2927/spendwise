from fastapi import FastAPI, HTTPException
from .repository import InMemoryExpenseRepository
from .models import Expense, Category
from datetime import date
from .errors import ExpenseNotFoundError

app = FastAPI()


def create_repo() -> InMemoryExpenseRepository:
    repo = InMemoryExpenseRepository()
    expense1 = Expense(
        id="E1",
        amount=50_000,
        category=Category.FOOD,
        spent_on=date.fromisoformat("2026-12-28"),
    )
    expense2 = Expense(
        id="E2",
        amount=120_000,
        category=Category.TRANSPORT,
        spent_on=date.fromisoformat("2026-12-28"),
    )
    expense3 = Expense(
        id="E3",
        amount=900_000,
        category=Category.BILLS,
        spent_on=date.fromisoformat("2026-12-29"),
    )
    repo.add(expense1)
    repo.add(expense2)
    repo.add(expense3)
    return repo


repo = create_repo()

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/expenses")
def list_all_expense(
    category: Category | None = None, min_amount: int = 0
) -> list[Expense]:
    all_items = repo.list_all()
    return [
        item
        for item in all_items
        if (item.category == category or category is None) and item.amount >= min_amount
    ]

@app.get("/expenses/{expense_id}")
def get_expense(expense_id: str) -> Expense:
    try:
        return repo.get(expense_id)
    except ExpenseNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

