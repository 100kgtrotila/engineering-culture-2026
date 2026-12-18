from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_substring_case_insensitively():
    storage.clear()
    client.post("/items", json={"title": "Оренда авто"})
    client.post("/items", json={"title": "ПРОДУКТИ"})
    client.post("/items", json={"title": "Таксі", "description": "Оренда авто"})

    response = client.get("/items", params={"q": "РЕНДА"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Оренда авто"]


def test_search_combines_status_and_sort():
    storage.clear()
    client.post("/items", json={"title": "Кава перша", "status": "done"})
    client.post("/items", json={"title": "Кава нова", "status": "new"})
    client.post("/items", json={"title": "Кава друга", "status": "done"})
    client.post("/items", json={"title": "Чай", "status": "done"})

    response = client.get("/items", params={"q": "каВА", "status": "done", "sort": "-created_at"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Кава друга", "Кава перша"]


def test_empty_search_preserves_list():
    storage.clear()
    client.post("/items", json={"title": "Оренда"})
    client.post("/items", json={"title": "Продукти"})

    assert client.get("/items", params={"q": ""}).json() == client.get("/items").json()
