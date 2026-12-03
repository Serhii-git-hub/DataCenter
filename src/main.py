from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from core.config import settings
from db.db_helper import db_helper
from fastapi.middleware.cors import CORSMiddleware

from routers.auth import router as auth_router
from routers.categories import router as category_router
from routers.suppliers import router as supplier_router
from routers.users import router as users_router
from routers.parts import router as parts_router
from routers.operations import router as operations_router
from routers.repair_requests import router as repair_requests_router
from routers.reports import router as reports_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

    await db_helper.dispose()

main_app = FastAPI(
    lifespan=lifespan
)

main_app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
main_app.include_router(auth_router)
main_app.include_router(category_router)
main_app.include_router(supplier_router)
main_app.include_router(users_router)
main_app.include_router(parts_router)
main_app.include_router(operations_router)
main_app.include_router(repair_requests_router)
main_app.include_router(reports_router)

if __name__ == "__main__":
    uvicorn.run('main:main_app',
                host=settings.run_config.host,
                port=settings.run_config.port ,
                reload=settings.run_config.reload)