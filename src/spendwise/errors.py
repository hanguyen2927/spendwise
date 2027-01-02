class SpendWiseError(Exception):
    """Base class for all errors in this app."""


class ExpenseError(SpendWiseError):
    """Base class for all expense errors in this app."""


class BudgetError(SpendWiseError):
    """Base class for all budget errors in this app."""


class InvalidExpenseError(ExpenseError):
    """Raised when an expense breaks a validation rule."""


class ExpenseNotFoundError(ExpenseError):
    def __init__(self, expense_id: str) -> None:
        super().__init__(f"Expense {expense_id} not found")
        self.expense_id = expense_id


class InvalidBudgetError(BudgetError):
    """Raised when a budget breaks a validation rule."""


class BudgetNotFoundError(BudgetError):
    def __init__(self, budget_id: str) -> None:
        super().__init__(f"Budget {budget_id} not found")
        self.budget_id = budget_id
