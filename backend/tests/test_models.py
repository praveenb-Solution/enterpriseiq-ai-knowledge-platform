import pytest
from alembic import command
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, StatementError

from app.models import Document, DocumentChunk, DocumentPermission, Membership, Organization, User
from tests.conftest import ALEMBIC


@pytest.fixture
def people(db):
    """Two organizations and one person."""
    bluebird = Organization(name="Bluebird Supply")
    harbor = Organization(name="Harbor Logistics")
    helen = User(email="helen@bluebird.example", full_name="Helen Park", password_hash="x")
    db.add_all([bluebird, harbor, helen])
    db.flush()
    return bluebird, harbor, helen


def make_document(organization, user, sha256="a" * 64):
    return Document(
        organization_id=organization.id,
        uploaded_by=user.id,
        filename="policy.pdf",
        content_type="application/pdf",
        size_bytes=100,
        sha256=sha256,
    )


def test_migrations_match_the_models():
    command.check(ALEMBIC)


def test_migrations_can_be_undone_and_repeated():
    command.downgrade(ALEMBIC, "base")
    command.upgrade(ALEMBIC, "head")


def test_one_person_can_have_different_roles_in_two_organizations(db, people):
    bluebird, harbor, helen = people
    db.add_all(
        [
            Membership(organization_id=bluebird.id, user_id=helen.id, role="admin"),
            Membership(organization_id=harbor.id, user_id=helen.id, role="member"),
        ]
    )
    db.flush()
    roles = db.scalars(select(Membership.role).where(Membership.user_id == helen.id)).all()
    assert sorted(roles) == ["admin", "member"]


def test_unknown_role_is_refused(db, people):
    bluebird, _, helen = people
    db.add(Membership(organization_id=bluebird.id, user_id=helen.id, role="king"))
    with pytest.raises(IntegrityError):
        db.flush()


@pytest.mark.parametrize("email", ["helen@bluebird.example", "Helen@Bluebird.example"])
def test_duplicate_or_uppercase_email_is_refused(db, people, email):
    db.add(User(email=email, full_name="Someone Else", password_hash="x"))
    with pytest.raises(IntegrityError):
        db.flush()


def test_same_file_is_refused_only_within_one_organization(db, people):
    bluebird, harbor, helen = people
    db.add_all([make_document(bluebird, helen), make_document(harbor, helen)])
    db.flush()
    db.add(make_document(bluebird, helen))
    with pytest.raises(IntegrityError):
        db.flush()


def test_new_document_is_private_and_waiting(db, people):
    document = make_document(people[0], people[2])
    db.add(document)
    db.flush()
    assert (document.visibility, document.status) == ("restricted", "uploaded")


def test_deleting_a_document_deletes_its_passages_and_permissions(db, people):
    bluebird, _, helen = people
    document = make_document(bluebird, helen)
    db.add(document)
    db.flush()
    db.add(DocumentChunk(document_id=document.id, position=0, content="Hi", embedding=[0.1] * 384))
    db.add(DocumentPermission(document_id=document.id, user_id=helen.id))
    db.flush()
    db.delete(document)
    db.flush()
    for table in (DocumentChunk, DocumentPermission):
        assert db.scalar(select(func.count()).select_from(table)) == 0


def test_vector_of_the_wrong_size_is_refused(db, people):
    document = make_document(people[0], people[2])
    db.add(document)
    db.flush()
    db.add(DocumentChunk(document_id=document.id, position=0, content="Hi", embedding=[0.1] * 3))
    with pytest.raises(StatementError):
        db.flush()
