from dataclasses import dataclass

from .errors import InvalidBudgetError
from .models import Category


@dataclass(frozen=True)
class Budget:
    id: str
    category: Category
    limit: int
    warn_at: int

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise InvalidBudgetError("id must not be blank")
        if not isinstance(self.limit, int):
            raise InvalidBudgetError(f"limit must be int, got {self.limit!r}")
        if self.limit <= 0:
            raise InvalidBudgetError("limit must be positive")
        if not isinstance(self.warn_at, int):
            raise InvalidBudgetError(f"warn_at must be int, got {self.warn_at!r}")
        if self.warn_at <= 0:
            raise InvalidBudgetError("warn_at must be positive")
        if self.warn_at > self.limit:
            raise InvalidBudgetError("warn_at must not be more than limit")
