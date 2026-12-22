"""Passwords are never stored. We store an Argon2 hash, which cannot be turned back."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

hasher = PasswordHasher()

# Checked when the email is unknown, so both cases take the same time.
UNKNOWN_USER_HASH = hasher.hash("no account has this password")


def hash_password(password: str) -> str:
    return hasher.hash(password)


def password_matches(password: str, stored_hash: str | None) -> bool:
    try:
        hasher.verify(stored_hash or UNKNOWN_USER_HASH, password)
    except (VerificationError, InvalidHashError):
        return False
    return stored_hash is not None
