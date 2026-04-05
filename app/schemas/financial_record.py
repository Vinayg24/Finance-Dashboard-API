import datetime as dt
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class RecordTypeSchema(str, Enum):
    income = "income"
    expense = "expense"


class FinancialRecordCreate(BaseModel):
    amount: float = Field(..., gt=0)
    type: RecordTypeSchema
    category: str = Field(..., min_length=1, max_length=128)
    date: dt.date
    notes: str | None = Field(None, max_length=4000)


class FinancialRecordUpdate(BaseModel):
    amount: float | None = Field(None, gt=0)
    type: RecordTypeSchema | None = None
    category: str | None = Field(None, min_length=1, max_length=128)
    date: dt.date | None = None
    notes: str | None = Field(None, max_length=4000)


class FinancialRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: float
    type: RecordTypeSchema
    category: str
    date: dt.date
    notes: str | None
    created_by: int
    is_deleted: bool
    created_at: dt.datetime
    updated_at: dt.datetime


class FinancialRecordListResponse(BaseModel):
    items: list[FinancialRecordOut]
    page: int
    page_size: int
    total: int
