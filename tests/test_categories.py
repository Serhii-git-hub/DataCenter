URL = "/api_v1/categories/"


async def test_list_requires_auth(client):
    assert (await client.get(URL)).status_code == 401


async def test_list_any_role(client, headers, category):
    for role in headers:
        r = await client.get(URL, headers=headers[role])
        assert r.status_code == 200
        assert r.json()[0]["name"] == "Test Category"


async def test_create(client, headers):
    r = await client.post(URL, json={"name": "RAM"}, headers=headers["admin"])
    assert r.status_code == 201
    assert r.json()["name"] == "RAM" and "category_id" in r.json()


async def test_create_duplicate(client, headers, category):
    r = await client.post(URL, json={"name": "Test Category"}, headers=headers["admin"])
    assert r.status_code == 409


async def test_create_validation(client, headers):
    r = await client.post(URL, json={"name": "ab"}, headers=headers["admin"])
    assert r.status_code == 422

async def test_create_forbidden(client, headers):
    for role in ("storekeeper", "master"):
        r = await client.post(URL, json={"name": "SSD"}, headers=headers[role])
        assert r.status_code == 403


async def test_update(client, headers, category):
    r = await client.patch(f"{URL}{category.category_id}", json={"name": "Renamed"},
                           headers=headers["admin"])
    assert r.status_code == 200 and r.json()["name"] == "Renamed"


async def test_update_not_found(client, headers):
    r = await client.patch(f"{URL}999", json={"name": "Renamed"}, headers=headers["admin"])
    assert r.status_code == 404


async def test_update_duplicate(client, headers, category):
    other = await client.post(URL, json={"name": "Other"}, headers=headers["admin"])
    r = await client.patch(f"{URL}{other.json()['category_id']}",
                           json={"name": "Test Category"}, headers=headers["admin"])
    assert r.status_code == 409


async def test_update_forbidden(client, headers, category):
    r = await client.patch(f"{URL}{category.category_id}", json={"name": "Hack"},
                           headers=headers["master"])
    assert r.status_code == 403


async def test_delete(client, headers, category):
    r = await client.delete(f"{URL}{category.category_id}", headers=headers["admin"])
    assert r.status_code == 204
    r = await client.delete(f"{URL}{category.category_id}", headers=headers["admin"])
    assert r.status_code == 404


async def test_delete_in_use(client, headers, part):
    r = await client.delete(f"{URL}{part.category_id}", headers=headers["admin"])
    assert r.status_code == 409
