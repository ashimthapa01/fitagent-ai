
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to FitAgent AI"


def test_health_check():
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "FitAgent AI Backend"
    }


def test_api_documentation():
    response = client.get("/docs")

    assert response.status_code == 200


def test_invalid_endpoint():
    response = client.get("/api/v1/invalid")

    assert response.status_code == 404




from unittest.mock import MagicMock, patch


def test_database_health_connected():
    mock_engine = MagicMock()

    with patch(
        "app.main.get_engine",
        return_value=mock_engine
    ):
        response = client.get("/api/v1/health/db")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected"
    }


def test_database_health_unavailable():
    with patch(
        "app.main.get_engine",
        side_effect=RuntimeError("Database configuration missing")
    ):
        response = client.get("/api/v1/health/db")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Database unavailable"
    }

