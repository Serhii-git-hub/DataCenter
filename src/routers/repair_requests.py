
from fastapi import Depends, HTTPException, APIRouter, Query
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from src.auth.deps import require_roles
from db.db_helper import db_helper
from model import User, RepairRequest
from schemas.common import Page
from schemas.repair_requests import RepairRequestRead, RepairRequestCreate, RepairRequestUpdate

router = APIRouter(prefix="/api_v1/repair_requests", tags=["repair_requests"])

@router.get('/', response_model= Page[RepairRequestRead])
async def get_repair_requests(
        search: str | None = None,
        status_filter: str | None = None,
        limit: int = Query(20, ge =1, le = 100),
        offset: int = Query(0, ge = 0),
        _: User = Depends(require_roles('admin', 'storekeeper', 'master')),
        session: AsyncSession = Depends(db_helper.session_getter)):

    query = select(RepairRequest)
    if search:
        pattern = f"%{search}%"
        query = query.where(RepairRequest.client_name.ilike(pattern) | RepairRequest.device.ilike(pattern))
    if status_filter is not None:
        query = query.where(RepairRequest.status == status_filter)

    total = await session.scalar(select(func.count()).select_from(query.subquery()))

    result = await session.execute(query.order_by(RepairRequest.created_at.desc()).limit(limit).offset(offset))

    return Page(items = result.scalars().all(), total = total, limit = limit, offset = offset)

@router.get('/{repair_request_id}', response_model=RepairRequestRead)
async def get_repair_request(repair_request_id: int,
                             _: User = Depends(require_roles('admin', 'storekeeper', 'master')),
                             session: AsyncSession = Depends(db_helper.session_getter)):
    repair_request = await session.get(RepairRequest, repair_request_id)
    if repair_request is None:
        raise HTTPException(status_code=404, detail="Repair Request not found")
    return repair_request

@router.post('/', response_model=RepairRequestRead, status_code=status.HTTP_201_CREATED)
async def create_repair_request(data: RepairRequestCreate,
                                user: User = Depends(require_roles('admin','master')),
                                session: AsyncSession = Depends(db_helper.session_getter)):
    request = RepairRequest(**data.model_dump(), user_id=user.user_id)
    session.add(request)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Repair Request is already created")
    await session.refresh(request)
    return request

@router.patch('/{repair_request_id}', response_model=RepairRequestRead)
async def update_repair_request(repair_request_id: int,
        data: RepairRequestUpdate,
        _: User = Depends(require_roles('admin' , 'master')),
        session: AsyncSession = Depends(db_helper.session_getter)):

    repair_request = await session.get(RepairRequest, repair_request_id)
    if repair_request is None:
        raise HTTPException(status_code=404, detail="Repair Request not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(repair_request, key, value)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Repair Request is already updated")
    await session.refresh(repair_request)
    return repair_request

@router.delete('/{repair_request_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_repair_request(
        repair_request_id: int,
        _: User = Depends(require_roles('admin')),
        session: AsyncSession = Depends(db_helper.session_getter),
                                ):
    repair_request = await session.get(RepairRequest, repair_request_id)
    if repair_request is None:
        raise HTTPException(status_code=404, detail="Repair Request not found")
    await session.delete(repair_request)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Repair Request is in use")



