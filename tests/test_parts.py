from decimal import Decimal

from model import Categories

URL = "/api_v1/parts/"


def body(category, **kw):
    return {"category_id": category.category_id, "name": "Kingston 16GB",
            "sku": "KNG-16", "price": "1200.50", "min_stock": 5, **kw}


async def test_create(client, headers, category):
    r = await client.post(URL, json=body(category), headers=headers["admin"])
    assert r.status_code == 201
    d = r.json()
    assert d["quantity"] == 0 and d["reserved"] == 0 and d["available"] == 0
    assert Decimal(d["price"]) == Decimal("1200.50")


async def test_create_unknown_category(client, headers, category):
    r = await client.post(URL, json=body(category, category_id=999), headers=headers["admin"])
    assert r.status_code == 404


async def test_create_duplicate_sku(client, headers, category):
    await client.post(URL, json=body(category), headers=headers["admin"])
    r = await client.post(URL, json=body(category), headers=headers["admin"])
    assert r.status_code == 409


async def test_create_negative_price(client, headers, category):
    r = await client.post(URL, json=body(category, price="-1"), headers=headers["admin"])
    assert r.status_code == 422


async def test_create_forbidden_and_unauthorized(client, headers, category):
    assert (await client.post(URL, json=body(category), headers=headers["master"])).status_code == 403
    assert (await client.post(URL, json=body(category))).status_code == 401


async def test_list_search_filter_pagination(client, headers, session, make_part):
    other = Categories(name="Other")
    session.add(other)
    await session.commit()
    await make_part(name="Alpha RAM", sku="A-1")
    await make_part(name="Beta SSD", sku="B-2")
    await make_part(name="Gamma CPU", sku="G-3", category_id=other.category_id)
    await make_part(name="P4", sku="P-4")
    await make_part(name="P5", sku="P-5")

    r = await client.get(URL, params={"search": "alpha"}, headers=headers["master"])
    assert r.status_code == 200 and r.json()["total"] == 1
    r = await client.get(URL, params={"search": "G-3"}, headers=headers["admin"])
    assert r.json()["total"] == 1
    r = await client.get(URL, params={"category_id": other.category_id}, headers=headers["admin"])
    assert r.json()["total"] == 1
    r = await client.get(URL, params={"limit": 2, "offset": 2}, headers=headers["admin"])
    d = r.json()
    assert d["total"] == 5 and len(d["items"]) == 2 and d["limit"] == 2


async def test_list_validation_and_auth(client, headers):
    assert (await client.get(URL, params={"limit": 0}, headers=headers["admin"])).status_code == 422
    assert (await client.get(URL)).status_code == 401


async def test_get_by_id(client, headers, part):
    r = await client.get(f"{URL}{part.part_id}", headers=headers["master"])
    assert r.status_code == 200 and r.json()["sku"] == "TP-1"
    assert (await client.get(f"{URL}999", headers=headers["master"])).status_code == 404


async def test_update(client, headers, part):
    r = await client.patch(f"{URL}{part.part_id}", json={"price": "1300"}, headers=headers["storekeeper"])
    assert r.status_code == 200
    assert Decimal(r.json()["price"]) == Decimal("1300") and r.json()["sku"] == "TP-1"


async def test_update_errors(client, headers, part, make_part):
    other = await make_part(sku="OTHER-1")
    assert (await client.patch(f"{URL}999", json={"price": "1"}, headers=headers["admin"])).status_code == 404
    r = await client.patch(f"{URL}{part.part_id}", json={"category_id": 999}, headers=headers["admin"])
    assert r.status_code == 422
    r = await client.patch(f"{URL}{other.part_id}", json={"sku": "TP-1"}, headers=headers["admin"])
    assert r.status_code == 409
    r = await client.patch(f"{URL}{part.part_id}", json={"price": "1"}, headers=headers["master"])
    assert r.status_code == 403


async def test_update_category_ok(client, headers, part, session):
    other = Categories(name="Other")
    session.add(other)
    await session.commit()
    r = await client.patch(f"{URL}{part.part_id}", json={"category_id": other.category_id},
                           headers=headers["admin"])
    assert r.status_code == 200 and r.json()["category_id"] == other.category_id


async def test_delete(client, headers, part):
    assert (await client.delete(f"{URL}{part.part_id}", headers=headers["storekeeper"])).status_code == 403
    assert (await client.delete(f"{URL}{part.part_id}", headers=headers["admin"])).status_code == 204
    assert (await client.delete(f"{URL}{part.part_id}", headers=headers["admin"])).status_code == 404


async def test_delete_in_use(client, headers, op, part, supplier):
    await op("storekeeper", part_id=part.part_id, type="receipt", quantity=1,
             supplier_id=supplier.supplier_id, price="10")
    r = await client.delete(f"{URL}{part.part_id}", headers=headers["admin"])
    assert r.status_code == 409