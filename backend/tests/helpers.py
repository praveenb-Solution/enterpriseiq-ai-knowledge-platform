PASSWORD = "correct horse battery"


def register(client, name, organization):
    """Create an account such as helen@example.com, and return its profile."""
    details = {
        "full_name": name.title(),
        "email": f"{name}@example.com",
        "password": PASSWORD,
        "organization_name": organization,
    }
    reply = client.post("/api/v1/auth/register", json=details)
    assert reply.status_code == 201, reply.text
    return reply.json()


def sign_in(client, name):
    """Return the header that proves who is asking."""
    form = {"username": f"{name}@example.com", "password": PASSWORD}
    reply = client.post("/api/v1/auth/login", data=form)
    assert reply.status_code == 200, reply.text
    return {"Authorization": f"Bearer {reply.json()['access_token']}"}
