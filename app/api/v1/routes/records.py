from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.db.session import get_db
from app.middlewares.role_guard import require_role
from app.models.user import User, UserRole
from app.schemas.financial_record import (
    FinancialRecordCreate,
    FinancialRecordListResponse,
    FinancialRecordOut,
    FinancialRecordUpdate,
)
from app.services import record_service

router = APIRouter()


def _can_use_filters(user: User) -> bool:
    return user.role in (UserRole.analyst, UserRole.admin)


@router.get("", response_model=FinancialRecordListResponse)
async def list_records(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    record_type: str | None = Query(None, alias="type"),
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> FinancialRecordListResponse:
    if current_user.role == UserRole.viewer and any(
        v is not None for v in (record_type, category, date_from, date_to)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Filters are not allowed for your role",
        )

    use_filters = _can_use_filters(current_user)
    items, total = await record_service.list_records(
        db,
        page=page,
        page_size=page_size,
        record_type=record_type,
        category=category,
        date_from=date_from,
        date_to=date_to,
        use_filters=use_filters,
    )
    return FinancialRecordListResponse(
        items=[FinancialRecordOut.model_validate(r) for r in items],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.post("", response_model=FinancialRecordOut, status_code=status.HTTP_201_CREATED)
async def create_record(
    payload: FinancialRecordCreate,
    current_user: Annotated[User, Depends(require_role(UserRole.admin))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FinancialRecordOut:
    record = await record_service.create_record(db, current_user, payload)
    return FinancialRecordOut.model_validate(record)


@router.get("/{record_id}", response_model=FinancialRecordOut)
async def get_record(
    record_id: int,
    _user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FinancialRecordOut:
    record = await record_service.get_record_by_id(db, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return FinancialRecordOut.model_validate(record)


@router.put("/{record_id}", response_model=FinancialRecordOut)
async def update_record(
    record_id: int,
    payload: FinancialRecordUpdate,
    _admin: Annotated[User, Depends(require_role(UserRole.admin))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FinancialRecordOut:
    record = await record_service.update_record(db, record_id, payload)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return FinancialRecordOut.model_validate(record)


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_record(
    record_id: int,
    _admin: Annotated[User, Depends(require_role(UserRole.admin))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    record = await record_service.soft_delete_record(db, record_id)
    if record is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
