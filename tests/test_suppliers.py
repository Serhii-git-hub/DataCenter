from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

URL = "/api_v1/suppliers/"


async def test_list_roles(client, headers, supplier):
    for role in ("admin", "storekeeper"):
        r = await client.get(URL, headers=headers[role])
        assert r.status_code == 200 and len(r.json()) == 1
    assert (await client.get(URL, headers=headers["master"])).status_code == 403


async def test_create_without_contact(client, headers):
    r = await client.post(URL, json={"name": "Acme"}, headers=headers["admin"])
    assert r.status_code == 201
    assert r.json()["contact"] is None


async def test_create_forbidden(client, headers):
    r = await client.post(URL, json={"name": "Acme"}, headers=headers["storekeeper"])
    assert r.status_code == 403


async def test_create_integrity_error(client, headers, monkeypatch):
    async def boom(self):
        raise IntegrityError("stmt", {}, Exception("boom"))

    monkeypatch.setattr(AsyncSession, "commit", boom)
    r = await client.post(URL, json={"name": "Acme"}, headers=headers["admin"])
    assert r.status_code == 409


async def test_update_keeps_contact(client, headers, supplier):
    r = await client.patch(f"{URL}{supplier.supplier_id}", json={"name": "New Name"},
                           headers=headers["admin"])
    assert r.status_code == 200
    assert r.json()["name"] == "New Name" and r.json()["contact"] == "tel: 123"


async def test_update_null_name_conflict(client, headers, supplier):
    r = await client.patch(f"{URL}{supplier.supplier_id}", json={"name": None},
                           headers=headers["admin"])
    assert r.status_code == 409


async def test_update_not_found(client, headers):
    r = await client.patch(f"{URL}999", json={"name": "Nope"}, headers=headers["admin"])
    assert r.status_code == 404


async def test_delete(client, headers, supplier):
    assert (await client.delete(f"{URL}{supplier.supplier_id}", headers=headers["admin"])).status_code == 204
    assert (await client.delete(f"{URL}{supplier.supplier_id}", headers=headers["admin"])).status_code == 404


async def test_delete_in_use(client, headers, op, part, supplier):
    r = await op("storekeeper", part_id=part.part_id, type="receipt", quantity=1,
                 supplier_id=supplier.supplier_id, price="10")
    assert r.status_code == 201
    r = await client.delete(f"{URL}{supplier.supplier_id}", headers=headers["admin"])
    assert r.status_code == 204