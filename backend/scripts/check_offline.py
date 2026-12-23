"""Proves that using the search model opens no internet connection.

Run it from the backend folder: python -m scripts.check_offline
"""

import socket

from app.rag.embeddings import embed

attempts = []


def refuse(self, address):
    attempts.append(address)
    raise OSError("Blocked by check_offline")


if __name__ == "__main__":
    socket.socket.connect = refuse
    embed(["Is anyone listening?"])
    print(f"Connections attempted: {len(attempts)}")
    raise SystemExit(1 if attempts else 0)
