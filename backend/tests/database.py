"""Makes empty databases for tests, next to the real one."""

import os
from pathlib import Path

import psycopg
from alembic import command
from alembic.config import Config
from dotenv import dotenv_values

BACKEND = Path(__file__).parents[1]
ALEMBIC = Config(BACKEND / "alembic.ini")


def environment() -> dict[str, str | None]:
    return {**dotenv_values(BACKEND.parent / ".env"), **os.environ}


def fresh_database(name: str) -> None:
    """Deletes the database with this name and makes it again, with all tables."""
    # A wrong name here would delete real data.
    if not name.endswith(("_test", "_browser")) or os.environ.get("POSTGRES_DB") != name:
        raise ValueError(f"{name} is not a test database.")
    env = environment()
    with psycopg.connect(
        host=env.get("POSTGRES_HOST", "localhost"),
        port=env.get("POSTGRES_PORT", "5433"),
        user=env["POSTGRES_USER"],
        password=env["POSTGRES_PASSWORD"],
        dbname="postgres",
        autocommit=True,
    ) as connection:
        connection.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        connection.execute(f'CREATE DATABASE "{name}"')
    command.upgrade(ALEMBIC, "head")
