import pytest_asyncio
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

URL = "/api_v1/operations/"


@pytest_asyncio.fixture
async def stocked(op, part, supplier):
    """Деталь із залишком 10."""
    r = await op("storekeeper", part_id=part.part_id, type="receipt", quantity=10,
                 supplier_id=supplier.supplier_id, price="1000")
    assert r.status_code == 201
    return part


async def test_receipt(op, get_part, part, supplier, users):
    r = await op("admin", part_id=part.part_id, type="receipt", quantity=10,
                 supplier_id=supplier.supplier_id, price="1000")
    assert r.status_code == 201
    assert r.json()["user_id"] == users["admin"].user_id
    assert (await get_part(part.part_id))["quantity"] == 10


async def test_receipt_unknown_supplier(op, part):
    r = await op("storekeeper", part_id=part.part_id, type="receipt", quantity=1, supplier_id=999)
    assert r.status_code == 404


async def test_unknown_part(op, supplier):
    r = await op("storekeeper", part_id=999, type="receipt", quantity=1, supplier_id=supplier.supplier_id)
    assert r.status_code == 404


async def test_unknown_request(op, stocked):
    r = await op("master", part_id=stocked.part_id, type="reserve", quantity=1, request_id=999)
    assert r.status_code == 404


async def test_schema_validation(op, part):
    assert (await op("storekeeper", part_id=part.part_id, type="receipt", quantity=5)).status_code == 422
    assert (await op("master", part_id=part.part_id, type="reserve", quantity=1)).status_code == 422
    assert (await op("storekeeper", part_id=part.part_id, type="write_off", quantity=0)).status_code == 422


async def test_reserve_and_issue(op, get_part, stocked, repair_request):
    pid, rid = stocked.part_id, repair_request.request_id
    assert (await op("master", part_id=pid, type="reserve", quantity=4, request_id=rid)).status_code == 201
    p = await get_part(pid)
    assert p["reserved"] == 4 and p["available"] == 6

    r = await op("master", part_id=pid, type="reserve", quantity=7, request_id=rid)
    assert r.status_code == 409

    assert (await op("storekeeper", part_id=pid, type="issue", quantity=4, request_id=rid)).status_code == 201
    p = await get_part(pid)
    assert p["quantity"] == 6 and p["reserved"] == 0

    r = await op("storekeeper", part_id=pid, type="issue", quantity=1, request_id=rid)
    assert r.status_code == 409


async def test_unreserve(op, get_part, stocked, repair_request):
    pid, rid = stocked.part_id, repair_request.request_id
    await op("master", part_id=pid, type="reserve", quantity=3, request_id=rid)
    assert (await op("master", part_id=pid, type="unreserve", quantity=2, request_id=rid)).status_code == 201
    assert (await get_part(pid))["reserved"] == 1
    r = await op("master", part_id=pid, type="unreserve", quantity=5, request_id=rid)
    assert r.status_code == 409


async def test_write_off(op, get_part, stocked, repair_request):
    pid = stocked.part_id
    r = await op("storekeeper", part_id=pid, type="write_off", quantity=2, reason="Брак")
    assert r.status_code == 201 and r.json()["reason"] == "Брак"
    assert (await get_part(pid))["quantity"] == 8
    assert (await op("storekeeper", part_id=pid, type="write_off", quantity=99)).status_code == 409


async def test_write_off_respects_reserve(op, stocked, repair_request):
    pid, rid = stocked.part_id, repair_request.request_id
    await op("master", part_id=pid, type="reserve", quantity=8, request_id=rid)
    r = await op("storekeeper", part_id=pid, type="write_off", quantity=3)
    assert r.status_code == 409


async def test_master_restrictions(op, stocked, supplier, repair_request):
    pid, rid = stocked.part_id, repair_request.request_id
    assert (await op("master", part_id=pid, type="receipt", quantity=1,
                     supplier_id=supplier.supplier_id)).status_code == 403
    assert (await op("master", part_id=pid, type="write_off", quantity=1)).status_code == 403
    assert (await op("master", part_id=pid, type="issue", quantity=1, request_id=rid)).status_code == 403
    assert (await op("master", part_id=pid, type="reserve", quantity=1, request_id=rid)).status_code == 201


async def test_create_requires_auth(client):
    r = await client.post(URL, json={"part_id": 1, "type": "write_off", "quantity": 1})
    assert r.status_code == 401


async def test_integrity_error_returns_409(op, part, supplier, monkeypatch):
    async def boom(self):
        raise IntegrityError("stmt", {}, Exception("boom"))

    monkeypatch.setattr(AsyncSession, "commit", boom)
    r = await op("storekeeper", part_id=part.part_id, type="receipt", quantity=1,
                 supplier_id=supplier.supplier_id)
    assert r.status_code == 409


async def test_journal(client, headers, op, stocked, repair_request):
    pid, rid = stocked.part_id, repair_request.request_id
    await op("master", part_id=pid, type="reserve", quantity=2, request_id=rid)
    await op("storekeeper", part_id=pid, type="write_off", quantity=1)

    r = await client.get(URL, headers=headers["admin"])
    assert r.status_code == 200 and r.json()["total"] == 3

    def total(**params):
        return client.get(URL, params=params, headers=headers["storekeeper"])

    assert (await total(part_id=pid)).json()["total"] == 3
    assert (await total(part_id=999)).json()["total"] == 0
    assert (await total(type_of="write_off")).json()["total"] == 1
    assert (await total(request_id=rid)).json()["total"] == 1
    assert (await total(date_from="2999-01-01T00:00:00")).json()["total"] == 0
    assert (await total(date_to="2000-01-01T00:00:00")).json()["total"] == 0
    assert (await total(date_from="2000-01-01T00:00:00", date_to="2999-01-01T00:00:00")).json()["total"] == 3
    page = (await total(limit=1, offset=1)).json()
    assert len(page["items"]) == 1 and page["total"] == 3


async def test_journal_forbidden(client, headers):
    assert (await client.get(URL, headers=headers["master"])).status_code == 403
    assert (await client.get(URL)).status_code == 401