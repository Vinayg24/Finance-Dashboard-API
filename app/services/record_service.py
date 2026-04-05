from datetime import UTC, date, datetime

from sqlalchemy import Select, and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.financial_record import FinancialRecord, RecordType
from app.models.user import User
from app.schemas.financial_record import FinancialRecordCreate, FinancialRecordUpdate


def _base_records_query() -> Select:
    return select(FinancialRecord).where(FinancialRecord.is_deleted.is_(False))


async def create_record(
    db: AsyncSession,
    creator: User,
    data: FinancialRecordCreate,
) -> FinancialRecord:
    record = FinancialRecord(
        amount=data.amount,
        type=RecordType(data.type.value),
        category=data.category.strip(),
        date=data.date,
        notes=data.notes.strip() if data.notes else None,
        created_by=creator.id,
        is_deleted=False,
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)
    await db.commit()
    return record


async def list_records(
    db: AsyncSession,
    *,
    page: int,
    page_size: int,
    record_type: str | None,
    category: str | None,
    date_from: date | None,
    date_to: date | None,
    use_filters: bool,
) -> tuple[list[FinancialRecord], int]:
    stmt = _base_records_query()
    count_stmt = select(func.count()).select_from(FinancialRecord).where(
        FinancialRecord.is_deleted.is_(False)
    )

    if use_filters:
        if record_type is not None:
            stmt = stmt.where(FinancialRecord.type == RecordType(record_type))
            count_stmt = count_stmt.where(FinancialRecord.type == RecordType(record_type))
        if category is not None:
            c = category.strip()
            stmt = stmt.where(FinancialRecord.category == c)
            count_stmt = count_stmt.where(FinancialRecord.category == c)
        if date_from is not None:
            stmt = stmt.where(FinancialRecord.date >= date_from)
            count_stmt = count_stmt.where(FinancialRecord.date >= date_from)
        if date_to is not None:
            stmt = stmt.where(FinancialRecord.date <= date_to)
            count_stmt = count_stmt.where(FinancialRecord.date <= date_to)

    count_result = await db.execute(count_stmt)
    total = int(count_result.scalar_one())

    stmt = stmt.order_by(FinancialRecord.date.desc(), FinancialRecord.id.desc())
    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)
    result = await db.execute(stmt)
    items = list(result.scalars().all())
    return items, total


async def get_record_by_id(db: AsyncSession, record_id: int) -> FinancialRecord | None:
    result = await db.execute(
        select(FinancialRecord).where(
            and_(FinancialRecord.id == record_id, FinancialRecord.is_deleted.is_(False))
        )
    )
    return result.scalar_one_or_none()


async def update_record(
    db: AsyncSession,
    record_id: int,
    data: FinancialRecordUpdate,
) -> FinancialRecord | None:
    record = await get_record_by_id(db, record_id)
    if record is None:
        return None
    if data.amount is not None:
        record.amount = data.amount
    if data.type is not None:
        record.type = RecordType(data.type.value)
    if data.category is not None:
        record.category = data.category.strip()
    if data.date is not None:
        record.date = data.date
    if data.notes is not None:
        record.notes = data.notes.strip() if data.notes else None

    record.updated_at = datetime.now(UTC)
    await db.flush()
    await db.refresh(record)
    await db.commit()
    return record


async def soft_delete_record(db: AsyncSession, record_id: int) -> FinancialRecord | None:
    record = await get_record_by_id(db, record_id)
    if record is None:
        return None
    record.is_deleted = True
    record.updated_at = datetime.now(UTC)
    await db.flush()
    await db.refresh(record)
    await db.commit()
    return record
