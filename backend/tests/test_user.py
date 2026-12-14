from fastapi.testclient import TestClient

from user_backend.__main__ import app
from user_backend.db.initdb import initdb

initdb()
client = TestClient(app)


def test_get_existed_user():
    data = {"name": "Ivan Ivanov", "age": 20, "male": True}
    created = client.post("/api/v1/users/", json=data)
    assert created.status_code == 201
    user_id = created.json()

    response = client.get(f"/api/v1/users/{user_id}")

    assert response.status_code == 200
    assert response.json() == {"id": user_id, **data}


def test_get_unexisted_user():
    response = client.get("/api/v1/users/-1")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user():
    data = {"name": "Anna Ivanova", "age": 22, "male": False}

    response = client.post("/api/v1/users/", json=data)

    assert response.status_code == 201
    user_id = response.json()
    assert isinstance(user_id, int)

    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    assert response.json() == {"id": user_id, **data}


def test_create_user_without_age():
    data = {"name": "Anna Ivanova", "male": False}

    response = client.post("/api/v1/users/", json=data)

    assert response.status_code == 422


def test_update_user_name():
    data = {"name": "Ivan Ivanov", "age": 20, "male": True}
    created = client.post("/api/v1/users/", json=data)
    assert created.status_code == 201
    user_id = created.json()

    response = client.put(
        f"/api/v1/users/{user_id}",
        json={"name": "New Ivan"},
    )

    assert response.status_code == 204

    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        "name": "New Ivan",
        "age": 20,
        "male": True,
    }


def test_delete_user():
    data = {"name": "Petr Petrov", "age": 25, "male": True}
    created = client.post("/api/v1/users/", json=data)
    assert created.status_code == 201
    user_id = created.json()

    response = client.delete(
        "/api/v1/users",
        params={"user_id": user_id},
    )

    assert response.status_code == 204
    assert client.get(f"/api/v1/users/{user_id}").status_code == 404
