from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from src.auth.deps import require_roles
from db.db_helper import db_helper
from model import User, Operations
from schemas.common import Page
from schemas.operations import OperationRead, OperationCreate
from services.inventory import apply_operation

router = APIRouter(prefix="/api_v1/operations", tags=["Operations"])


@router.post("/", response_model=OperationRead, status_code=status.HTTP_201_CREATED)
async def create_operation(
        data: OperationCreate,
        user: User = Depends(require_roles('admin', 'storekeeper' , 'master')),
        session: AsyncSession = Depends(db_helper.session_getter)):
    return  await apply_operation(session, data, user)


@router.get("/", response_model=Page[OperationRead])
async def get_operations(
        part_id: int | None = None,
        type_of: str | None = None,
        request_id: int | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        limit: int = Query(20, ge=1, le=100),
        offset: int = Query(0, ge=0),
        _: User = Depends(require_roles('admin', 'storekeeper')),
        session: AsyncSession = Depends(db_helper.session_getter)
):
    query = select(Operations)
    if part_id is not None:
        query = query.where(Operations.part_id == part_id)
    if type_of is not None:
        query = query.where(Operations.type == type_of)
    if request_id is not None:
        query = query.where(Operations.request_id == request_id)
    if date_from is not None:
        query = query.where(Operations.created_at >= date_from)
    if date_to is not None:
        query = query.where(Operations.created_at <= date_to)

    total = await session.scalar(select(func.count()).select_from(query.subquery()))

    result = await session.execute(query.order_by(Operations.created_at.desc()).limit(limit).offset(offset))

    return Page(items = result.scalars().all() , total = total, limit =limit, offset =offset)

