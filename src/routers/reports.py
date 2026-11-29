from datetime import datetime
from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.deps import require_roles
from db.db_helper import db_helper
from model import User, Part, Categories, Operations, RepairRequest
from schemas.reports import StockReport, StockRow, ShortageReport, ShortageRow, MovementReport, MovementRow, \
    RequestUsageReport, RequestUsageRow

router = APIRouter(prefix="/api_v1/reports", tags=["Reports"])

@router.get("/stock", response_model = StockReport)
async def get_stock_report(
        category_id: int | None = None,
        _: User = Depends(require_roles('admin', 'storekeeper', 'master')),
        session: AsyncSession = Depends(db_helper.session_getter)
):

        stock_report = select(Part.sku,
                                          Part.name, Categories.name.label("category") ,
                                          Part.quantity, Part.reserved).join(
            Categories,
            Categories.category_id == Part.category_id).order_by(Part.name)
        if category_id is not None:
            stock_report = stock_report.where(Part.category_id == category_id)

        result = await session.execute(stock_report)

        rows = result.all()

        return StockReport(rows = [StockRow(**row._asdict()) for row in rows], total_items=len(rows))

@router.get('/shortage' , response_model = ShortageReport)
async def get_shortage_report(
        _: User = Depends(require_roles('admin', 'storekeeper')),
        session: AsyncSession = Depends(db_helper.session_getter)
):
    shortage_report = select(Part.sku, Part.name,
                             (Part.quantity - Part.reserved).label("available"), Part.min_stock).where(
        Part.quantity - Part.reserved <= Part.min_stock
    ).order_by(Part.quantity - Part.reserved)

    result = await session.execute(shortage_report)

    rows = result.all()

    return ShortageReport(rows = [ShortageRow(**row._asdict()) for row in rows], total_items=len(rows))
@router.get('/movements' , response_model = MovementReport)
async def get_movement_report( type_of: str | None = None,
                               date_from: datetime | None = None,
                               date_to: datetime | None = None,
    _: User = Depends(require_roles('admin', 'storekeeper')),
    session: AsyncSession = Depends(db_helper.session_getter)
):
    movement_report = select(
        Operations.created_at, Operations.type,
        Part.name.label("part_name"), Operations.quantity,
        User.full_name.label("user_name"),
    ).join(
        Part, Part.part_id == Operations.part_id
    ).join(User, User.user_id == Operations.user_id).order_by(
        Operations.created_at.desc()
    )

    if type_of is not None:
       movement_report = movement_report.where(Operations.type == type_of)
    if date_from is not None:
        movement_report = movement_report.where(Operations.created_at >= date_from)
    if date_to is not None:
        movement_report = movement_report.where(Operations.created_at <= date_to)

    result = await session.execute(movement_report)
    rows = result.all()
    counter = Counter(row.type for row in rows)

    return MovementReport(
        rows= [MovementRow(**rows._asdict()) for row in rows],
        total_operations= len(rows),
        by_type = dict(counter)
    )

@router.get('/request_usage', response_model = RequestUsageReport)
async def get_request_usage_report(
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        _: User = Depends(require_roles('admin')),
        session: AsyncSession = Depends(db_helper.session_getter)
):
    request_usage_report = select(
        RepairRequest.request_id,
        RepairRequest.device,
        Part.name.label("part_name"),
        Operations.quantity,
    ).select_from(
        Operations
    ).join(
        RepairRequest, RepairRequest.request_id == Operations.request_id
    ).join(
        Part, Part.part_id == Operations.part_id
    ).where(
        Operations.type == "issue"
    ).order_by(
        RepairRequest.request_id
    )

    if date_from is not None:
        request_usage_report = request_usage_report.where(Operations.created_at >= date_from)
    if date_to is not None:
        request_usage_report = request_usage_report.where(Operations.created_at <= date_to)

    result = await session.execute(request_usage_report)
    rows = result.all()

    return RequestUsageReport(
        rows = [RequestUsageRow(**rows._asdict()) for row in rows],
        total_quantity = sum(row.quantity for row in rows)
    )