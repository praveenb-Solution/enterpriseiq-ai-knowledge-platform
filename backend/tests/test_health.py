from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_reports_ok():
    reply = client.get("/api/v1/health")
    assert reply.status_code == 200
    assert reply.json() == {"status": "ok", "service": "EnterpriseIQ"}


def test_unknown_address_returns_404():
    assert client.get("/api/v1/nothing-here").status_code == 404
