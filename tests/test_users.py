import hashlib

from sqlalchemy import select

from app.models import User


def test_user_crud_and_hash(api, user, user_data):
    path = f"/users/{user['id']}"
    assert user == {"id": user["id"], "name": user_data["name"], "email": user_data["email"]}
    assert api.get("/users").json() == [user]
    assert api.get(path).json() == user

    async def read_hash():
        async with api.app.state.sessions() as session:
            return await session.scalar(select(User.hashed_password))

    initial = api.portal.call(read_hash)
    scheme, rounds, salt, digest = initial.split("$")
    calculated = hashlib.pbkdf2_hmac(
        "sha256", user_data["password"].encode(), bytes.fromhex(salt), int(rounds)
    )
    assert scheme == "pbkdf2_sha256" and calculated.hex() == digest
    data = {"name": "Анна Иванова", "email": "anna@example.com"}
    assert api.put(path, json=data).json() == {"id": user["id"], **data}
    assert api.portal.call(read_hash) == initial
    assert api.put(path, json={**data, "password": "changed-password"}).status_code == 200
    assert api.portal.call(read_hash) != initial
    response = api.delete(path)
    assert response.status_code == 204 and not response.content
    assert api.get(path).status_code == 404
    assert api.put(path, json=data).status_code == 404
    assert api.delete(path).status_code == 404


def test_user_conflict_and_validation(api, user, user_data):
    assert api.post("/users", json={**user_data, "email": "ANNA@example.com"}).status_code == 409
    assert api.post("/users", json={**user_data, "email": "wrong"}).status_code == 422
    invalid_password = api.post("/users", json={**user_data, "password": "tiny!"})
    assert invalid_password.status_code == 422
    assert "tiny!" not in invalid_password.text
    assert api.put(f"/users/{user['id']}", json={}).status_code == 422
    assert api.get("/users/0").status_code == 422
