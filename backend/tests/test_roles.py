import uuid

import pytest

from app.models import Membership
from tests.helpers import register, sign_in


@pytest.fixture
def bluebird(client, db):
    """Helen is an admin of Bluebird, Victor is a member, and Nadia is an outsider."""
    organization_id = register(client, "helen", "Bluebird Supply")["memberships"][0][
        "organization_id"
    ]
    victor = register(client, "victor", "Victor's Company")
    register(client, "nadia", "Harbor Logistics")
    db.add(
        Membership(
            organization_id=uuid.UUID(organization_id),
            user_id=uuid.UUID(victor["id"]),
            role="member",
        )
    )
    db.commit()
    return f"/api/v1/organizations/{organization_id}"


@pytest.mark.parametrize(
    "name, organization, members", [("helen", 200, 200), ("victor", 200, 403), ("nadia", 404, 404)]
)
def test_who_can_see_what(client, bluebird, name, organization, members):
    headers = sign_in(client, name)
    assert client.get(bluebird, headers=headers).status_code == organization
    assert client.get(f"{bluebird}/members", headers=headers).status_code == members


def test_role_belongs_to_one_organization_only(client, bluebird):
    """Victor is an admin of his own company. That gives him no power at Bluebird."""
    headers = sign_in(client, "victor")
    assert client.get(bluebird, headers=headers).json()["your_role"] == "member"


def test_admin_sees_only_their_own_members(client, bluebird):
    members = client.get(f"{bluebird}/members", headers=sign_in(client, "helen")).json()
    assert [(m["full_name"], m["role"]) for m in members] == [
        ("Helen", "admin"),
        ("Victor", "member"),
    ]


def test_outsider_cannot_tell_whether_an_organization_exists(client, bluebird):
    headers = sign_in(client, "nadia")
    real = client.get(bluebird, headers=headers)
    invented = client.get(f"/api/v1/organizations/{uuid.uuid4()}", headers=headers)
    assert (real.status_code, real.json()) == (invented.status_code, invented.json())


def test_sign_in_is_required(client, bluebird):
    assert client.get(bluebird).status_code == 401
