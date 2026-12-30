
import pytest
from unittest.mock import MagicMock

from sqlalchemy.exc import SQLAlchemyError

from api.app.core.database import get_db


def test_root_endpoint(client):
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Welcome to Scalable E-Commerce API"
    assert data["version"] == "1.0.0"
    assert data["status"] == "running"


def test_application_health(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["service"] == "Scalable E-Commerce API"
    assert "timestamp" in data


def test_database_health_success(client):
    mock_db = MagicMock()

    mock_db.execute.return_value.scalar_one.return_value = (
        "scalable_ecommerce"
    )

    def override_get_db():
        yield mock_db

    client.app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/v1/health/db")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert data["database_name"] == "scalable_ecommerce"


def test_database_health_failure(client):
    mock_db = MagicMock()

    mock_db.execute.side_effect = SQLAlchemyError(
        "Database connection failed"
    )

    def override_get_db():
        yield mock_db

    client.app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/v1/health/db")
    finally:
        client.app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 503

    data = response.json()

    assert data["error"]["code"] == 503
    assert data["error"]["message"] == (
        "The request could not be completed."
    )
