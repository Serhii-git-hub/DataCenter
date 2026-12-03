import os
from decimal import Decimal

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from auth.security import create_access_token, hash_password
from core.config import settings
from db.db_helper import db_helper
from main import main_app
from model import Categories, Part, RepairRequest, Supplier, User

PASSWORD = "test_password"
PASSWORD_HASH = hash_password(PASSWORD)  # argon2 повільний, тому хешуємо один раз


def _test_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        return url
    return settings.database_config.url.rsplit("/", 1)[0] + "/datacenter_test"


TEST_URL = _test_url()
assert TEST_URL.endswith("_test"), "Тести мають працювати лише з базою *_test"


@pytest_asyncio.fixture
async def engine():
    eng = create_async_engine(TEST_URL, poolclass=NullPool)
    async with eng.begin() as conn:
        await conn.execute(text(
            "TRUNCATE operations, repair_requests, parts, categories, "
            "suppliers, users RESTART IDENTITY CASCADE"))
    yield eng
    await eng.dispose()


@pytest_asyncio.fixture
async def session(engine):
    factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    async with factory() as s:
        yield s


@pytest_asyncio.fixture
async def client(engine):
    factory = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)

    async def override():
        async with factory() as s:
            yield s

    main_app.dependency_overrides[db_helper.session_getter] = override
    async with AsyncClient(transport=ASGITransport(app=main_app),
                           base_url="http://test") as c:
        yield c
    main_app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def users(session):
    result = {}
    for role in ("admin", "storekeeper", "master"):
        u = User(full_name=f"Test {role}", login=role,
                 password_hash=PASSWORD_HASH, role=role)
        session.add(u)
        result[role] = u
    await session.commit()
    return result


@pytest.fixture
def headers(users):
    return {
        role: {"Authorization": f"Bearer {create_access_token(u.user_id, u.role)}"}
        for role, u in users.items()
    }


@pytest_asyncio.fixture
async def category(session):
    c = Categories(name="Test Category")
    session.add(c)
    await session.commit()
    return c


@pytest_asyncio.fixture
async def supplier(session):
    s = Supplier(name="Test Supplier", contact="tel: 123")
    session.add(s)
    await session.commit()
    return s


@pytest_asyncio.fixture
async def make_part(session, category):
    counter = {"n": 0}

    async def _make(**kw):
        counter["n"] += 1
        data = dict(category_id=category.category_id, name=f"Part {counter['n']}",
                    sku=f"SKU-{counter['n']}", price=Decimal("100.00"), min_stock=0)
        data.update(kw)
        p = Part(**data)
        session.add(p)
        await session.commit()
        return p

    return _make


@pytest_asyncio.fixture
async def part(make_part):
    return await make_part(name="Test Part", sku="TP-1", min_stock=2)


@pytest_asyncio.fixture
async def make_request(session, users):
    async def _make(**kw):
        data = dict(user_id=users["master"].user_id, client_name="Ivan Petrenko",
                    phone="0501112233", device="Laptop",
                    fault_description="Does not boot")
        data.update(kw)
        r = RepairRequest(**data)
        session.add(r)
        await session.commit()
        return r

    return _make


@pytest_asyncio.fixture
async def repair_request(make_request):
    return await make_request()


@pytest.fixture
def op(client, headers):
    async def _op(role, **body):
        return await client.post("/api_v1/operations/", json=body, headers=headers[role])

    return _op


@pytest.fixture
def get_part(client, headers):
    async def _get(part_id):
        r = await client.get(f"/api_v1/parts/{part_id}", headers=headers["admin"])
        return r.json()

    return _get