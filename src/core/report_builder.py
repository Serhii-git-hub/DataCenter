from collections import Counter
from datetime import datetime

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.db_helper import db_helper
from model import User, Categories, Part, Operations, RepairRequest
from schemas.reports import StockReport, StockRow, ShortageReport, ShortageRow, MovementReport, MovementRow, \
    RequestUsageReport, RequestUsageRow


async def build_stock_report(
    session: AsyncSession = Depends(db_helper.session_getter),
    category_id: int | None = None,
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

async def build_shortage_report(session: AsyncSession = Depends(db_helper.session_getter)):
    shortage_report = select(Part.sku, Part.name,
                             (Part.quantity - Part.reserved).label("available"), Part.min_stock).where(
        Part.quantity - Part.reserved <= Part.min_stock
    ).order_by(Part.quantity - Part.reserved)

    result = await session.execute(shortage_report)

    rows = result.all()

    return ShortageReport(rows=[ShortageRow(**row._asdict()) for row in rows], total_items=len(rows))

async def build_movement_report(session: AsyncSession, type_of: str | None,
                                date_from: datetime | None,
                                date_to: datetime | None) -> MovementReport:
    query = (
        select(Operations.created_at, Operations.type,
               Part.name.label("part_name"), Operations.quantity,
               User.full_name.label("user_name"))
        .join(Part, Part.part_id == Operations.part_id)
        .join(User, User.user_id == Operations.user_id)
        .order_by(Operations.created_at.desc())
    )
    if type_of is not None:
        query = query.where(Operations.type == type_of)
    if date_from is not None:
        query = query.where(Operations.created_at >= date_from)
    if date_to is not None:
        query = query.where(Operations.created_at <= date_to)

    result = await session.execute(query)
    rows = result.all()
    return MovementReport(
        rows=[MovementRow(**row._asdict()) for row in rows],
        total_operations=len(rows),
        by_type=dict(Counter(row.type for row in rows)),
    )

async def build_request_usage_report(session: AsyncSession,
                                     date_from: datetime | None,
                                     date_to: datetime | None) -> RequestUsageReport:
    query = (
        select(RepairRequest.request_id, RepairRequest.device,
               Part.name.label("part_name"), Operations.quantity)
        .select_from(Operations)
        .join(RepairRequest, RepairRequest.request_id == Operations.request_id)
        .join(Part, Part.part_id == Operations.part_id)
        .where(Operations.type == "issue")
        .order_by(RepairRequest.request_id)
    )
    if date_from is not None:
        query = query.where(Operations.created_at >= date_from)
    if date_to is not None:
        query = query.where(Operations.created_at <= date_to)

    result = await session.execute(query)
    rows = result.all()
    return RequestUsageReport(
        rows=[RequestUsageRow(**row._asdict()) for row in rows],
        total_quantity=sum(row.quantity for row in rows),
    )