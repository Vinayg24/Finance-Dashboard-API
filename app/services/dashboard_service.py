from sqlalchemy import case, extract, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial_record import FinancialRecord, RecordType
from app.schemas.dashboard import CategoryBreakdownItem, MonthlyTrendItem
from app.schemas.financial_record import FinancialRecordOut


async def get_summary(db: AsyncSession) -> tuple[float, float, float]:
    income_expr = func.coalesce(
        func.sum(case((FinancialRecord.type == RecordType.income, FinancialRecord.amount), else_=0.0)),
        0.0,
    )
    expense_expr = func.coalesce(
        func.sum(case((FinancialRecord.type == RecordType.expense, FinancialRecord.amount), else_=0.0)),
        0.0,
    )
    stmt = select(income_expr, expense_expr).where(FinancialRecord.is_deleted.is_(False))
    result = await db.execute(stmt)
    row = result.one()
    total_income = float(row[0])
    total_expenses = float(row[1])
    net_balance = total_income - total_expenses
    return total_income, total_expenses, net_balance


async def get_category_breakdown(db: AsyncSession) -> list[CategoryBreakdownItem]:
    # Expense totals per category (typical dashboard use)
    stmt = (
        select(FinancialRecord.category, func.sum(FinancialRecord.amount))
        .where(
            FinancialRecord.is_deleted.is_(False),
            FinancialRecord.type == RecordType.expense,
        )
        .group_by(FinancialRecord.category)
        .order_by(FinancialRecord.category)
    )
    result = await db.execute(stmt)
    return [CategoryBreakdownItem(category=r[0], total=float(r[1])) for r in result.all()]


async def get_monthly_trends(db: AsyncSession) -> list[MonthlyTrendItem]:
    year = extract("year", FinancialRecord.date)
    month = extract("month", FinancialRecord.date)
    income_sum = func.coalesce(
        func.sum(case((FinancialRecord.type == RecordType.income, FinancialRecord.amount), else_=0.0)),
        0.0,
    )
    expense_sum = func.coalesce(
        func.sum(case((FinancialRecord.type == RecordType.expense, FinancialRecord.amount), else_=0.0)),
        0.0,
    )
    stmt = (
        select(year, month, income_sum, expense_sum)
        .where(FinancialRecord.is_deleted.is_(False))
        .group_by(year, month)
        .order_by(year, month)
    )
    result = await db.execute(stmt)
    items: list[MonthlyTrendItem] = []
    for y, m, inc, exp in result.all():
        ym = f"{int(y)}-{int(m):02d}"
        items.append(MonthlyTrendItem(year_month=ym, income=float(inc), expense=float(exp)))
    return items


async def get_recent_transactions(db: AsyncSession, limit: int = 10) -> list[FinancialRecordOut]:
    stmt = (
        select(FinancialRecord)
        .where(FinancialRecord.is_deleted.is_(False))
        .order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
        .limit(limit)
    )
    result = await db.execute(stmt)
    records = list(result.scalars().all())
    return [FinancialRecordOut.model_validate(r) for r in records]
