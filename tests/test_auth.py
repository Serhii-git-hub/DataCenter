import jwt
import pytest

from auth.security import (create_access_token, decode_token,
                           hash_password, verify_password)


async def test_login_ok(client, users):
    r = await client.post("/auth/login", data={"username": "admin", "password": "test_password"})
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "bearer"
    assert decode_token(body["access_token"])["role"] == "admin"


async def test_login_wrong_password(client, users):
    r = await client.post("/auth/login", data={"username": "admin", "password": "wrong"})
    assert r.status_code == 401


async def test_login_unknown_user(client, users):
    r = await client.post("/auth/login", data={"username": "nobody", "password": "x"})
    assert r.status_code == 401


async def test_me_ok(client, headers):
    r = await client.get("/auth/me", headers=headers["master"])
    assert r.status_code == 200
    assert r.json()["login"] == "master"
    assert "password_hash" not in r.json()


async def test_me_without_token(client):
    assert (await client.get("/auth/me")).status_code == 401


async def test_me_invalid_token(client):
    r = await client.get("/auth/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401


async def test_me_user_deleted(client, users):
    token = create_access_token(9999, "admin")
    r = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_password_hashing():
    h = hash_password("abc12345")
    assert h.startswith("$argon2")
    assert verify_password("abc12345", h)
    assert not verify_password("wrong", h)


def test_token_roundtrip():
    data = decode_token(create_access_token(7, "master"))
    assert data["sub"] == "7" and data["role"] == "master"


def test_decode_invalid_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_token("not-a-token")