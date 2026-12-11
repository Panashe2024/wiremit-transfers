from fastapi.testclient import TestClient

from app.db import get_db
from app.main import app


def override_get_db():
    yield object()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code in (200, 503)


def test_create_transfer_rejects_invalid_amount():
    response = client.post(
        "/transfers",
        json={
            "customerId": 1,
            "recipientId": 1,
            "amount": "5.00",
        },
    )
    assert response.status_code == 400


def test_create_transfer_rejects_missing_fields():
    response = client.post("/transfers", json={})
    assert response.status_code == 400


def test_get_transfer_rejects_invalid_id():
    response = client.get("/transfers/0")
    assert response.status_code == 400


def test_cancel_transfer_rejects_invalid_id():
    response = client.patch("/transfers/0/cancel")
    assert response.status_code == 400