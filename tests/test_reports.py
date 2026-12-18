import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app, raise_server_exceptions=False)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    titles = ['Покупка, "спільна"', "Другий запис"]
    for title in titles:
        assert client.post("/items", json={"title": title}).status_code == 201

    response = client.get("/reports/export.csv", params={"filename": "report.csv"})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert [row["title"] for row in rows] == titles
    assert (tmp_path / "exports" / "report.csv").read_text(encoding="utf-8").splitlines() == (
        response.text.splitlines()
    )


@pytest.mark.parametrize("filename", ["../outside.csv", r"..\outside.csv"])
def test_export_rejects_unsafe_filename(tmp_path, monkeypatch, filename):
    monkeypatch.chdir(tmp_path)
    storage.clear()

    response = client.get("/reports/export.csv", params={"filename": filename})

    assert response.status_code == 422
    assert not (tmp_path / "outside.csv").exists()


def test_export_rejects_absolute_filename(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    outside = tmp_path / "outside.csv"

    response = client.get("/reports/export.csv", params={"filename": str(outside)})

    assert response.status_code == 422
    assert not outside.exists()
