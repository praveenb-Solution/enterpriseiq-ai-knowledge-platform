"""Creates an invented company, so the app can be shown without real people or files.

Run it from the backend folder: python -m scripts.make_demo
Add --replace to delete the demo company and create it again.
"""

import json
import secrets
import sys

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import PROJECT_ROOT, settings
from app.core.database import SessionLocal
from app.ingestion.process import process_document
from app.models import AuditLog, Document, Membership, Organization, User
from app.security.passwords import hash_password
from app.services import documents

COMPANY = "Bluebird Supply"
PEOPLE = {
    "helen@bluebird.example": ("Helen Park", "admin"),
    "maya@bluebird.example": ("Maya Chen", "member"),  # works in finance
    "victor@bluebird.example": ("Victor Ruiz", "member"),  # works in the warehouse
}
# Only Maya and the admin may read this one. It is the center of the demo.
SALARIES = """Bluebird Supply Director Salaries

Operations director
The operations director earns 148,000 dollars per year.

Sales director
The sales director earns 139,000 dollars per year, plus a bonus of up to 10 percent.
"""


class DemoExists(Exception):
    pass


def make_demo(session_factory: sessionmaker, replace: bool = False) -> str:
    """Returns the password of the three demo people. It is new every time."""
    password = secrets.token_urlsafe(12)
    with session_factory() as db:
        old = db.scalar(select(Organization).where(Organization.name == COMPANY))
        if old and not replace:
            raise DemoExists
        if old:
            _delete(db, old)
        company = Organization(name=COMPANY)
        db.add(company)
        db.flush()
        members = {}
        for email, (name, role) in PEOPLE.items():
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(email=email)
                db.add(user)
            user.full_name, user.password_hash = name, hash_password(password)
            db.flush()
            members[name] = Membership(organization_id=company.id, user_id=user.id, role=role)
            db.add(members[name])
        db.commit()

        helen, maya = members["Helen Park"], members["Maya Chen"]
        files = [
            (path.name, path.read_bytes(), "organization", [])
            for path in sorted((PROJECT_ROOT / "sample_documents").iterdir())
            if path.suffix in {".pdf", ".docx", ".txt"}
        ]
        files.append(("director-salaries.txt", SALARIES.encode(), "restricted", [maya.user_id]))
        for name, data, visibility, readers in files:
            document = documents.upload(db, helen, name, data, visibility, readers)
            process_document(document.id, session_factory)
            db.refresh(document)
            if document.status != "ready":
                raise RuntimeError(f"{name}: {document.error_message}")

    # The storage folder is private and is never sent to GitHub.
    login = settings.storage_folder / "demo-login.json"
    login.touch(mode=0o600)
    login.write_text(json.dumps({"password": password}))
    return password


def _delete(db: Session, company: Organization) -> None:
    for document in db.scalars(select(Document).where(Document.organization_id == company.id)):
        documents.remove(db, document.uploaded_by, document)
    db.execute(delete(AuditLog).where(AuditLog.organization_id == company.id))
    db.delete(company)
    db.commit()


if __name__ == "__main__":
    try:
        new_password = make_demo(SessionLocal, replace="--replace" in sys.argv)
    except DemoExists:
        raise SystemExit(
            f"{COMPANY} already exists. To delete it with all its documents and conversations, "
            "and create it again, run: python -m scripts.make_demo --replace"
        ) from None
    print(f"\n{COMPANY} is ready. Everyone has the same password: {new_password}")
    for address, (person, position) in PEOPLE.items():
        print(f"  {person} ({position}): {address}")
