URL = "/api_v1/users/"
NEW = {"full_name": "New Person", "login": "newuser", "password": "secret123", "role": "master"}


async def test_list(client, headers):
    r = await client.get(URL, headers=headers["admin"])
    assert r.status_code == 200 and len(r.json()) == 3
    assert all("password_hash" not in u for u in r.json())


async def test_list_forbidden_and_unauthorized(client, headers):
    assert (await client.get(URL, headers=headers["storekeeper"])).status_code == 403
    assert (await client.get(URL)).status_code == 401


async def test_get_by_id(client, headers, users):
    r = await client.get(f"{URL}{users['master'].user_id}", headers=headers["admin"])
    assert r.status_code == 200 and r.json()["login"] == "master"
    assert (await client.get(f"{URL}999", headers=headers["admin"])).status_code == 404


async def test_create_and_login(client, headers):
    r = await client.post(URL, json=NEW, headers=headers["admin"])
    assert r.status_code == 201
    assert "password" not in r.json() and "password_hash" not in r.json()
    login = await client.post("/auth/login", data={"username": "newuser", "password": "secret123"})
    assert login.status_code == 200


async def test_create_duplicate_login(client, headers, users):
    r = await client.post(URL, json={**NEW, "login": "admin"}, headers=headers["admin"])
    assert r.status_code == 409


async def test_create_validation(client, headers):
    assert (await client.post(URL, json={**NEW, "password": "123"}, headers=headers["admin"])).status_code == 422
    assert (await client.post(URL, json={**NEW, "role": "boss"}, headers=headers["admin"])).status_code == 422


async def test_update_password(client, headers, users):
    uid = users["master"].user_id
    r = await client.patch(f"{URL}{uid}", json={"password": "brandnew1"}, headers=headers["admin"])
    assert r.status_code == 200
    ok = await client.post("/auth/login", data={"username": "master", "password": "brandnew1"})
    old = await client.post("/auth/login", data={"username": "master", "password": "test_password"})
    assert ok.status_code == 200 and old.status_code == 401


async def test_update_name_keeps_password(client, headers, users):
    uid = users["master"].user_id
    r = await client.patch(f"{URL}{uid}", json={"full_name": "Renamed Master"}, headers=headers["admin"])
    assert r.status_code == 200 and r.json()["full_name"] == "Renamed Master"
    ok = await client.post("/auth/login", data={"username": "master", "password": "test_password"})
    assert ok.status_code == 200


async def test_update_not_found(client, headers):
    r = await client.patch(f"{URL}999", json={"full_name": "Nobody Here"}, headers=headers["admin"])
    assert r.status_code == 404


async def test_update_duplicate_login(client, headers, users):
    r = await client.patch(f"{URL}{users['master'].user_id}", json={"login": "admin"},
                           headers=headers["admin"])
    assert r.status_code == 409


async def test_delete_self(client, headers, users):
    r = await client.delete(f"{URL}{users['admin'].user_id}", headers=headers["admin"])
    assert r.status_code == 409


async def test_delete_not_found(client, headers):
    assert (await client.delete(f"{URL}999", headers=headers["admin"])).status_code == 404


async def test_delete_other(client, headers, users):
    r = await client.delete(f"{URL}{users['storekeeper'].user_id}", headers=headers["admin"])
    assert r.status_code == 204


async def test_delete_in_use(client, headers, users, repair_request):
    r = await client.delete(f"{URL}{users['master'].user_id}", headers=headers["admin"])
    assert r.status_code == 409