import pytest
from fastapi.testclient import TestClient

from main import GrantStore, app, get_store

BODY = {"employee_id": "E1", "grant_type": "RSU", "units": 100, "grant_date": "2026-01-15"}


@pytest.fixture
def client():
    fresh = GrantStore()
    app.dependency_overrides[get_store] = lambda: fresh
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_create_and_get(client):
    created = client.post("/grants", json=BODY)
    assert created.status_code == 201
    assert client.get("/grants/1").json() == created.json()


def test_list_filters_by_employee(client):
    client.post("/grants", json=BODY)
    client.post("/grants", json={**BODY, "employee_id": "E2"})
    result = client.get("/grants", params={"employee_id": "E2"}).json()
    assert [g["employee_id"] for g in result] == ["E2"]


def test_delete(client):
    client.post("/grants", json=BODY)
    assert client.delete("/grants/1").status_code == 204
    assert client.get("/grants/1").status_code == 404


def test_invalid_body_returns_422(client):
    assert client.post("/grants", json={**BODY, "units": 0}).status_code == 422
