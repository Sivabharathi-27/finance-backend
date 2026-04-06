from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TransactionType(str, Enum):
    income  = "income"
    expense = "expense"


class TransactionCreate(BaseModel):
    title:    str            = Field(..., min_length=1, max_length=100, example="Grocery run")
    amount:   float          = Field(..., gt=0, example=49.99)
    category: Optional[str] = Field(default="general", max_length=50, example="food")
    type:     TransactionType = Field(default=TransactionType.expense, example="expense")


class TransactionResponse(BaseModel):
    id:         int
    title:      str
    amount:     float
    category:   Optional[str]
    type:       Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class SummaryResponse(BaseModel):
    total_income:       float
    total_expense:      float
    balance:            float
    category_breakdown: dict


class DeleteResponse(BaseModel):
    message: str
    id:      int
