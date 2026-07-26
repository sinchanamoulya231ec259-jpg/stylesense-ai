from fastapi.testclient import TestClient

from app.main import create_app


def test_health_unversioned() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "stylesense-api"}


def test_health_v1() -> None:
    client = TestClient(create_app())

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "stylesense-api"}
