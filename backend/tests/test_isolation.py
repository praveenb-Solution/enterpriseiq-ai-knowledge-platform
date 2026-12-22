"""Proves that one organization cannot reach another's data.

The tests read the list of endpoints from the API itself. Any endpoint added later under
/organizations/{organization_id} is checked automatically.
"""

import uuid

import pytest

from app.main import app
from tests.helpers import register, sign_in

PREFIX = "/api/v1/organizations/{organization_id}"
ENDPOINTS = [
    (method.upper(), path)
    for path, methods in app.openapi()["paths"].items()
    if path.startswith(PREFIX)
    for method in methods
]


@pytest.fixture
def companies(client):
    return {
        name: register(client, name, company)["memberships"][0]["organization_id"]
        for name, company in [("helen", "Bluebird Supply"), ("nadia", "Harbor Logistics")]
    }


def call(client, method, path, organization_id, headers=None):
    path = path.replace("{organization_id}", organization_id)
    for name in ("{user_id}", "{invitation_id}", "{document_id}"):
        path = path.replace(name, str(uuid.uuid4()))
    return client.request(method, path, headers=headers)


def test_the_list_of_endpoints_is_not_empty():
    assert len(ENDPOINTS) >= 14


@pytest.mark.parametrize("method, path", ENDPOINTS)
def test_every_endpoint_refuses_strangers_and_other_companies(client, companies, method, path):
    assert call(client, method, path, companies["helen"]).status_code == 401
    nadia = sign_in(client, "nadia")
    reply = call(client, method, path, companies["helen"], nadia)
    assert (reply.status_code, reply.json()) == (404, {"detail": "Organization not found."})


def test_admin_cannot_touch_another_company_through_their_own_address(client, companies):
    helen, nadia = sign_in(client, "helen"), sign_in(client, "nadia")
    mine = f"/api/v1/organizations/{companies['nadia']}"
    theirs = f"/api/v1/organizations/{companies['helen']}"
    body = {"email": "victor@example.com"}
    invitation = client.post(f"{theirs}/invitations", json=body, headers=helen).json()["id"]
    helen_id = client.get("/api/v1/auth/me", headers=helen).json()["id"]

    for address in (f"{mine}/invitations/{invitation}", f"{mine}/members/{helen_id}"):
        assert client.delete(address, headers=nadia).status_code == 404
    assert len(client.get(f"{theirs}/invitations", headers=helen).json()) == 1
    assert len(client.get(f"{theirs}/members", headers=helen).json()) == 1
