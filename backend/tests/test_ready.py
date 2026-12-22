from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.main import app

client = TestClient(app)


def test_ready_when_the_database_answers():
    reply = client.get("/api/v1/health/ready")
    assert reply.status_code == 200
    assert reply.json() == {"status": "ready", "database": "ok"}


def test_not_ready_when_the_database_is_down():
    nothing_here = create_engine("postgresql+psycopg://user:secret@127.0.0.1:1/none")

    def broken_db():
        with Session(nothing_here) as session:
            yield session

    app.dependency_overrides[get_db] = broken_db
    try:
        reply = client.get("/api/v1/health/ready")
    finally:
        app.dependency_overrides.clear()
    assert reply.status_code == 503
    assert reply.json() == {"detail": "The database is not available."}
