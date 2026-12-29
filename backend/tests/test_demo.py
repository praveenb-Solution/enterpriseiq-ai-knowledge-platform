from contextlib import nullcontext

import pytest
from sqlalchemy import func, select

from app.core.config import settings
from app.models import Document, Membership, User
from app.rag.search import search
from scripts.make_demo import DemoExists, make_demo
from tests.helpers import register

QUESTION = "What does the operations director earn?"


@pytest.fixture
def factory(client, db):  # client: keeps the files in a temporary folder
    return lambda: nullcontext(db)


def files_found(db, email):
    membership = db.scalar(select(Membership).join(User).where(User.email == email))
    return {passage.filename for passage in search(db, membership, QUESTION, 20)}


def test_only_maya_and_the_admin_find_the_salaries(db, factory):
    make_demo(factory)
    assert "director-salaries.txt" in files_found(db, "maya@bluebird.example")
    assert "director-salaries.txt" in files_found(db, "helen@bluebird.example")
    victor = files_found(db, "victor@bluebird.example")
    assert victor and "director-salaries.txt" not in victor


def test_demo_people_can_sign_in(client, factory):
    password = make_demo(factory)
    form = {"username": "victor@bluebird.example", "password": password}
    assert client.post("/api/v1/auth/login", data=form).status_code == 200


def test_existing_company_is_replaced_only_when_asked(client, db, factory):
    register(client, "nadia", "Harbor Logistics")
    first = make_demo(factory)
    with pytest.raises(DemoExists):
        make_demo(factory)
    assert make_demo(factory, replace=True) != first
    assert db.scalar(select(func.count()).select_from(Document)) == 10
    assert db.scalar(select(User).where(User.full_name.ilike("nadia%"))) is not None
    stored = [path for path in settings.storage_folder.iterdir() if path.suffix != ".json"]
    assert len(stored) == 10  # no files of the old company are left behind
