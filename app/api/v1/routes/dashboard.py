from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.dashboard import (
    CategoryBreakdownItem,
    DashboardSummary,
    MonthlyTrendItem,
    RecentTransactionsResponse,
)
from app.services import dashboard_service

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DashboardSummary:
    income, expenses, net = await dashboard_service.get_summary(db)
    return DashboardSummary(
        total_income=income,
        total_expenses=expenses,
        net_balance=net,
    )


@router.get("/category-breakdown", response_model=list[CategoryBreakdownItem])
async def category_breakdown(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[CategoryBreakdownItem]:
    return await dashboard_service.get_category_breakdown(db)


@router.get("/monthly-trends", response_model=list[MonthlyTrendItem])
async def monthly_trends(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[MonthlyTrendItem]:
    return await dashboard_service.get_monthly_trends(db)


@router.get("/recent-transactions", response_model=RecentTransactionsResponse)
async def recent_transactions(
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> RecentTransactionsResponse:
    items = await dashboard_service.get_recent_transactions(db, limit=10)
    return RecentTransactionsResponse(items=items)
