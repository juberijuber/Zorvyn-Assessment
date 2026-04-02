from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime
from enum import Enum


class RecordType(str, Enum):
    income = "income"
    expense = "expense"


# ── Input Schemas ─────────────────────────────────────────────────────────────

class RecordCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Must be a positive number")
    type: RecordType
    category: str = Field(..., min_length=1, max_length=100, examples=["Salary"])
    date: date
    notes: Optional[str] = Field(None, max_length=500)


class RecordUpdate(BaseModel):
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[date] = None
    notes: Optional[str] = Field(None, max_length=500)


# ── Response Schemas ──────────────────────────────────────────────────────────

class RecordResponse(BaseModel):
    id: int
    created_by: Optional[int]
    amount: float
    type: RecordType
    category: str
    date: date
    notes: Optional[str]
    is_deleted: bool
    created_at: datetime
    updated_at: datetime


# ── Filter Schema (query params) ──────────────────────────────────────────────

class RecordFilters(BaseModel):
    type: Optional[RecordType] = None
    category: Optional[str] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=100)
