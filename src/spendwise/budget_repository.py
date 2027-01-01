from typing import Protocol

from .budget_models import Budget
from .errors import BudgetNotFoundError


class BudgetRepository(Protocol):
    def add(self, budget: Budget) -> None: ...

    def get(self, budget_id: str) -> Budget: ...

    def list_all(self) -> list[Budget]: ...

    def update(self, budget: Budget) -> None: ...

    def delete(self, budget_id: str) -> None: ...


class InMemoryBudgetRepository:
    def __init__(self) -> None:  # constructor
        self._items: dict[str, Budget] = {}  # one dict per object

    def add(self, budget: Budget) -> None:
        self._items[budget.id] = budget

    def get(self, budget_id: str) -> Budget:
        self._check_budget_exist(budget_id)
        return self._items[budget_id]

    def list_all(self) -> list[Budget]:
        return list(self._items.values())

    def update(self, budget: Budget) -> None:
        self._check_budget_exist(budget_id=budget.id)
        self.add(budget)

    def delete(self, budget_id: str) -> None:
        self._check_budget_exist(budget_id=budget_id)
        del self._items[budget_id]

    def _check_budget_exist(self, budget_id: str) -> None:
        if budget_id not in self._items:
            raise BudgetNotFoundError(budget_id)
