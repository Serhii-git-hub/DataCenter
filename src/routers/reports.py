from datetime import datetime
from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.deps import require_roles
from core.report_builder import build_stock_report, build_shortage_report, build_movement_report, build_request_usage_report
from db.db_helper import db_helper
from model import User
from schemas.reports import StockReport,ShortageReport,  MovementReport, RequestUsageReport
from services.pdf import render_table_pdf

router = APIRouter(prefix="/api_v1/reports", tags=["Reports"])

@router.get("/stock", response_model = StockReport)
async def get_stock_report(
        category_id: int | None = None,
        _: User = Depends(require_roles('admin', 'storekeeper', 'master')),
        session: AsyncSession = Depends(db_helper.session_getter)
):
    return await build_stock_report(session, category_id)

@router.get("/stock/pdf")
async def get_stock_pdf(category_id: int | None = None,
                        user: User = Depends(require_roles("admin", "storekeeper", "master")),
                        session: AsyncSession = Depends(db_helper.session_getter)):
    report = await build_stock_report(session, category_id)
    pdf = render_table_pdf(
        title="Звіт: залишки комплектуючих",
        headers=["Артикул", "Назва", "Категорія", "Залишок", "Резерв"],
        rows=[[r.sku, r.name, r.category, r.quantity, r.reserved] for r in report.rows],
        summary=f"Усього позицій: {report.total_items}",
        author=user.full_name,
    )
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="stock_report.pdf"'},
    )

@router.get('/shortage' , response_model = ShortageReport)
async def get_shortage_report(
        _: User = Depends(require_roles('admin', 'storekeeper')),
        session: AsyncSession = Depends(db_helper.session_getter)
):
    return await build_shortage_report(session)

@router.get("/shortage/pdf")
async def get_shortage_pdf(
        user: User = Depends(require_roles("admin", "storekeeper")),
        session: AsyncSession = Depends(db_helper.session_getter)):
    report = await build_shortage_report(session)
    pdf = render_table_pdf(
        title="Звіт: дефіцит комплектуючих",
        headers=["Артикул", "Назва", "Доступно", "Мін. запас"],
        rows=[[r.sku, r.name, r.available, r.min_stock] for r in report.rows],
        summary=f"Позицій у дефіциті: {report.total_items}",
        author=user.full_name,
    )
    return Response(content=pdf, media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="shortage_report.pdf"'})
@router.get('/movements' , response_model = MovementReport)
async def get_movement_report( type_of: str | None = None,
                               date_from: datetime | None = None,
                               date_to: datetime | None = None,
    _: User = Depends(require_roles('admin', 'storekeeper')),
    session: AsyncSession = Depends(db_helper.session_getter)
):
   return await build_movement_report(session, type_of, date_from, date_to)

@router.get("/movements/pdf")
async def get_movement_pdf(
        type_of: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        user: User = Depends(require_roles("admin", "storekeeper")),
        session: AsyncSession = Depends(db_helper.session_getter)):
    report = await build_movement_report(session, type_of, date_from, date_to)
    by_type = ", ".join(f"{k}: {v}" for k, v in report.by_type.items())
    pdf = render_table_pdf(
        title="Звіт: журнал руху комплектуючих",
        headers=["Дата й час", "Тип", "Деталь", "Кількість", "Виконавець"],
        rows=[[r.created_at.strftime("%d.%m.%Y %H:%M"), r.type, r.part_name,
               r.quantity, r.user_name] for r in report.rows],
        summary=f"Операцій: {report.total_operations}. За типами: {by_type or '-'}",
        author=user.full_name,
    )
    return Response(content=pdf, media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="movements_report.pdf"'})

@router.get('/request-usage', response_model = RequestUsageReport)
async def get_request_usage_report(
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        _: User = Depends(require_roles('admin')),
        session: AsyncSession = Depends(db_helper.session_getter)
):
    return await build_request_usage_report(session, date_from, date_to)

@router.get('/request_usage/pdf')
async def get_request_usage_pdf(
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        user: User = Depends(require_roles("admin")),
        session: AsyncSession = Depends(db_helper.session_getter)):
    report = await build_request_usage_report(session, date_from, date_to)
    pdf = render_table_pdf(
        title="Звіт: використання комплектуючих за заявками",
        headers=["Заявка", "Пристрій", "Деталь", "Кількість"],
        rows=[[r.request_id, r.device, r.part_name, r.quantity] for r in report.rows],
        summary=f"Видано всього: {report.total_quantity}",
        author=user.full_name,
    )
    return Response(content=pdf, media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="request_usage_report.pdf"'})