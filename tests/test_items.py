from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_partial_update_changes_only_provided_fields():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Продукти", "description": "Супермаркет", "status": "new"},
    ).json()
    item_id = created["id"]

    updated = client.patch(f"/items/{item_id}", json={"status": "done"})
    assert updated.status_code == 200
    body = updated.json()
    assert body["title"] == "Продукти"
    assert body["description"] == "Супермаркет"
    assert body["status"] == "done"

    renamed = client.patch(f"/items/{item_id}", json={"title": "Продукти на поїздку"})
    assert renamed.status_code == 200
    assert renamed.json()["title"] == "Продукти на поїздку"
    assert renamed.json()["status"] == "done"


def test_update_missing_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})
    assert response.status_code == 404


def test_delete_item_returns_204_and_removes_it():
    storage.clear()

    created = client.post("/items", json={"title": "Помилковий чек"}).json()
    item_id = created["id"]

    deleted = client.delete(f"/items/{item_id}")
    assert deleted.status_code == 204
    assert client.get("/items").json() == []


def test_delete_missing_or_deleted_item_returns_404():
    storage.clear()

    created = client.post("/items", json={"title": "Дублікат"}).json()
    item_id = created["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404


def test_create_item_rejects_oversized_description():
    storage.clear()

    ok = client.post("/items", json={"title": "Довгий чек", "description": "x" * 2000})
    assert ok.status_code == 201

    too_long = client.post("/items", json={"title": "Завеликий опис", "description": "x" * 2001})
    assert too_long.status_code == 422


def test_update_item_rejects_oversized_description():
    storage.clear()

    item_id = client.post("/items", json={"title": "Запис"}).json()["id"]
    too_long = client.patch(f"/items/{item_id}", json={"description": "x" * 2001})
    assert too_long.status_code == 422
