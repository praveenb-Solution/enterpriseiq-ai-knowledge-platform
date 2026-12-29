from app.core.database import Database
from app.security.roles import OrganizationMember
from app.services import limits


def count_question(membership: OrganizationMember, db: Database) -> None:
    limits.count(db, (limits.ASK, membership.user_id))
