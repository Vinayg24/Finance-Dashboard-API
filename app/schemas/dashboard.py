from datetime import date

from pydantic import BaseModel, Field

from app.schemas.financial_record import FinancialRecordOut


class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float


class CategoryBreakdownItem(BaseModel):
    category: str
    total: float


class MonthlyTrendItem(BaseModel):
    year_month: str = Field(..., description="YYYY-MM")
    income: float
    expense: float


class RecentTransactionsResponse(BaseModel):
    items: list[FinancialRecordOut]
