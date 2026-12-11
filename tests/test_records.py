"""Automated tests. Each test uses a fresh temporary database."""

import pytest
from fastapi.testclient import TestClient

from main import app

HEADERS = {"X-Token": "secret-token-123"}
VALID_BODY = {
    "title": "Salary",
    "amount": 1500.5,
    "type": "income",
    "date": "2026-01-31",
    "category": "Work",
}


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Point the app at a temp database, so the real finance.db is untouched."""
    monkeypatch.setenv("FINANCE_DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.delenv("API_TOKEN", raising=False)
    with TestClient(app) as test_client:  # "with" runs startup (creates table)
        yield test_client


def test_create_record(client):
    response = client.post("/records", json=VALID_BODY, headers=HEADERS)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Salary"


def test_get_all_records(client):
    assert client.get("/records", headers=HEADERS).json() == []
    client.post("/records", json=VALID_BODY, headers=HEADERS)
    response = client.get("/records", headers=HEADERS)
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_record_by_id(client):
    created = client.post("/records", json=VALID_BODY, headers=HEADERS).json()
    response = client.get(f"/records/{created['id']}", headers=HEADERS)
    assert response.status_code == 200
    assert response.json() == created


def test_delete_record(client):
    created = client.post("/records", json=VALID_BODY, headers=HEADERS).json()
    assert client.delete(f"/records/{created['id']}", headers=HEADERS).status_code == 200
    assert client.get(f"/records/{created['id']}", headers=HEADERS).status_code == 404


def test_missing_token(client):
    assert client.get("/records").status_code == 401


def test_wrong_token(client):
    response = client.get("/records", headers={"X-Token": "wrong"})
    assert response.status_code == 401


def test_nonexistent_id(client):
    assert client.get("/records/999", headers=HEADERS).status_code == 404
    assert client.delete("/records/999", headers=HEADERS).status_code == 404


def test_invalid_amount(client):
    body = {**VALID_BODY, "amount": -5}
    assert client.post("/records", json=body, headers=HEADERS).status_code == 422
    body = {**VALID_BODY, "amount": 0}
    assert client.post("/records", json=body, headers=HEADERS).status_code == 422


def test_invalid_type(client):
    body = {**VALID_BODY, "type": "gift"}
    assert client.post("/records", json=body, headers=HEADERS).status_code == 422


def test_invalid_title(client):
    body = {**VALID_BODY, "title": "ab"}
    assert client.post("/records", json=body, headers=HEADERS).status_code == 422


def test_sql_injection_text_is_stored_safely(client):
    body = {**VALID_BODY, "title": "x'); DROP TABLE records;--"}
    assert client.post("/records", json=body, headers=HEADERS).status_code == 201
    assert len(client.get("/records", headers=HEADERS).json()) == 1