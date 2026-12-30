"""Runs all tests in a separate database, so your real data is never touched."""

import os
import uuid

import pytest

from tests.database import environment, fresh_database
from tests.helpers import PretendModel, pretend_embed, register, sign_in

TEST_DATABASE = environment()["POSTGRES_DB"].removesuffix("_test") + "_test"
os.environ["POSTGRES_DB"] = TEST_DATABASE

from app.core.database import engine  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def test_database():
    fresh_database(TEST_DATABASE)
    yield
    engine.dispose()


@pytest.fixture
def db():
    """A database session whose changes are undone after each test."""
    from sqlalchemy.orm import Session

    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


@pytest.fixture
def client(db, tmp_path, monkeypatch):
    """Calls the API, using the same test database session."""
    from contextlib import nullcontext

    from fastapi.testclient import TestClient

    from app.core.config import settings
    from app.core.database import get_db, get_session_factory
    from app.main import app
    from app.rag import embeddings

    monkeypatch.setattr(settings, "storage_folder", tmp_path)
    monkeypatch.setattr(embeddings, "embed", pretend_embed)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_session_factory] = lambda: lambda: nullcontext(db)
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def bluebird(client, db):
    """Helen is the admin. Victor and Maya are members. Returns the address and their ids."""
    from app.models import Membership

    helen = register(client, "helen", "Bluebird Supply")
    organization_id = helen["memberships"][0]["organization_id"]
    ids = {"helen": helen["id"]}
    for name in ("victor", "maya"):
        ids[name] = register(client, name, f"{name}'s company")["id"]
        db.add(
            Membership(
                organization_id=uuid.UUID(organization_id),
                user_id=uuid.UUID(ids[name]),
                role="member",
            )
        )
    db.commit()
    return f"/api/v1/organizations/{organization_id}", ids


@pytest.fixture
def base(bluebird):
    return f"{bluebird[0]}/documents"


@pytest.fixture
def helen(client, bluebird):
    return sign_in(client, "helen")


@pytest.fixture
def model(client):
    from app.main import app
    from app.rag.llm import get_language_model

    pretend = PretendModel()
    app.dependency_overrides[get_language_model] = lambda: pretend
    return pretend
