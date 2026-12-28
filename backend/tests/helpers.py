import json
import math
import re
from zlib import crc32

PASSWORD = "correct horse battery"
TEXT = b"The office closes at 6 pm on Fridays."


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


def pretend_embed(texts):
    """A fast stand-in for the real model: texts that share words get similar vectors."""
    vectors = []
    for text in texts:
        vector = [0.0] * 384
        for word in re.findall(r"\w+", text.lower()):
            vector[crc32(word.encode()) % 384] += 1.0
        length = math.hypot(*vector) or 1.0
        vectors.append([number / length for number in vector])
    return vectors


def upload(client, base, headers, name="hours.txt", data=TEXT, **form):
    return client.post(base, files={"file": (name, data)}, data=form, headers=headers)


class PretendModel:
    """Gives a prepared reply and remembers what it was sent."""

    name = "pretend"

    def __init__(self):
        self.reply = reply(("Visitors park behind the building.", [1]))
        self.received = []

    def complete(self, instructions, message, schema):
        self.received.append(json.loads(message))
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


def reply(*statements, found=True):
    items = [{"text": text, "sources": sources} for text, sources in statements]
    return json.dumps({"answer_found": found, "statements": items})
