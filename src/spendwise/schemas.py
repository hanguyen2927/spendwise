from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from .models import Category


class ExpenseCreate(BaseModel):
    amount: int = Field(gt=0)
    category: Category
    spent_on: date
    note: str = Field(default="", max_length=200)


class ExpenseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    amount: int
    category: Category
    spent_on: date
    note: str
