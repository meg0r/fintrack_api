from datetime import datetime
from decimal import Decimal
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=100)


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    type: Literal["income", "expense"]


class CategoryResponse(BaseModel):
    id: int
    name: str
    type: str
    model_config = ConfigDict(from_attributes=True)


class TransactionCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    category_id: int
    description: Optional[str] = Field(None, min_length=1, max_length=255)
    occurred_at: Optional[datetime] = None


class TransactionResponse(BaseModel):
    id: int
    amount: Decimal
    category_id: int
    description: Optional[str]
    occurred_at: Optional[datetime]
    model_config = ConfigDict(from_attributes=True)


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=2)
    category_id: Optional[int] = None
    description: Optional[str] = Field(None, min_length=1, max_length=255)
    occurred_at: Optional[datetime] = None


class CategorySummary(BaseModel):
    category_id: int
    category_name: str
    type: str
    total: Decimal


class AnalyticsSummaryResponse(BaseModel):
    month: str
    total_income: Decimal
    total_expense: Decimal
    balance: Decimal
    by_category: List[CategorySummary]
