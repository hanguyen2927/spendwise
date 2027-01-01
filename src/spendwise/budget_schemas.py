from pydantic import BaseModel, ConfigDict, Field

from .models import Category


class BudgetCreate(BaseModel):
    limit: int = Field(gt=0)
    category: Category
    warn_at: int = Field(gt=0)


class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    limit: int
    category: Category
    warn_at: int
