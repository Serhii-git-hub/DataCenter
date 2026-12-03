URL = "/api_v1/repair_requests/"
BODY = {"client_name": "Olena Koval", "phone": "0672223344",
        "device": "PC-01", "fault_description": "Overheats"}


async def test_create_by_master(client, headers, users):
    r = await client.post(URL, json=BODY, headers=headers["master"])
    assert r.status_code == 201, f'{r.text}'
    d = r.json()
    assert d["status"] == "diagnostic" and d["user_id"] == users["master"].user_id


async def test_create_by_admin_and_forbidden(client, headers):
    assert (await client.post(URL, json=BODY, headers=headers["admin"])).status_code == 201
    assert (await client.post(URL, json=BODY, headers=headers["storekeeper"])).status_code == 403


async def test_create_validation(client, headers):
    r = await client.post(URL, json={**BODY, "client_name": "ab"}, headers=headers["master"])
    assert r.status_code == 422


async def test_list_search_filter_pagination(client, headers, make_request):
    await make_request(client_name="Alice Smith", device="Lenovo")
    await make_request(client_name="Bob Brown", device="Dell", status="done")
    await make_request(client_name="Carl Jones", device="Asus")

    for role in headers:
        assert (await client.get(URL, headers=headers[role])).status_code == 200
    r = await client.get(URL, params={"search": "dell"}, headers=headers["admin"])
    assert r.json()["total"] == 1
    r = await client.get(URL, params={"status": "done"}, headers=headers["admin"])
    assert r.json()["total"] == 3
    r = await client.get(URL, params={"limit": 2}, headers=headers["admin"])
    assert r.json()["total"] == 3 and len(r.json()["items"]) == 2
    assert (await client.get(URL)).status_code == 401


async def test_get_by_id(client, headers, repair_request):
    r = await client.get(f"{URL}{repair_request.request_id}", headers=headers["storekeeper"])
    assert r.status_code == 200
    assert (await client.get(f"{URL}999", headers=headers["admin"])).status_code == 404


async def test_update(client, headers, repair_request):
    r = await client.patch(f"{URL}{repair_request.request_id}", json={"status": "in_process"},
                           headers=headers["master"])
    assert r.status_code == 200
    assert r.json()["status"] == "in_process" and r.json()["client_name"] == "Ivan Petrenko"


async def test_update_errors(client, headers, repair_request):
    rid = repair_request.request_id
    assert (await client.patch(f"{URL}999", json={"phone": "123"}, headers=headers["admin"])).status_code == 404
    assert (await client.patch(f"{URL}{rid}", json={"status": "foo"}, headers=headers["admin"])).status_code == 422
    assert (await client.patch(f"{URL}{rid}", json={"client_name": None}, headers=headers["admin"])).status_code == 409
    assert (await client.patch(f"{URL}{rid}", json={"phone": "123"}, headers=headers["storekeeper"])).status_code == 403


async def test_delete(client, headers, repair_request):
    rid = repair_request.request_id
    assert (await client.delete(f"{URL}{rid}", headers=headers["master"])).status_code == 403
    assert (await client.delete(f"{URL}{rid}", headers=headers["admin"])).status_code == 204
    assert (await client.delete(f"{URL}{rid}", headers=headers["admin"])).status_code == 404


async def test_delete_in_use(client, headers, op, part, supplier, repair_request):
    await op("storekeeper", part_id=part.part_id, type="receipt", quantity=5,
             supplier_id=supplier.supplier_id, price="10")
    await op("master", part_id=part.part_id, type="reserve", quantity=1,
             request_id=repair_request.request_id)
    r = await client.delete(f"{URL}{repair_request.request_id}", headers=headers["admin"])
    assert r.status_code == 204