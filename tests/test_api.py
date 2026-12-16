from fastapi.testclient import TestClient

from app.main import app


def test_health_without_redis():
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] in {"ok", "degraded"}


def test_invalid_prime_request():
    response = TestClient(app).post("/api/primes", json={"numbers": []})
    assert response.status_code == 422
