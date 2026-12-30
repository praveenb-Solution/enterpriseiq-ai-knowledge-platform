from typing import Annotated

from fastapi import APIRouter, Query

from app.core.database import Database
from app.schemas.analytics import Analytics
from app.security.roles import OrganizationAdmin
from app.services import analytics

router = APIRouter(prefix="/organizations/{organization_id}/analytics", tags=["dashboard"])


@router.get("")
def read_analytics(
    admin: OrganizationAdmin,
    db: Database,
    days: Annotated[int, Query(ge=1, le=90)] = 30,
    time_zone: Annotated[str, Query(max_length=64)] = "UTC",
) -> Analytics:
    return analytics.summarize(db, admin.organization_id, days, time_zone)
