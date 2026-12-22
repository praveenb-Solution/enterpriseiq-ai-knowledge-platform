from fastapi import FastAPI

from app.api import auth, health, invitations, organizations
from app.core.errors import Problem, show_problem

app = FastAPI(
    title="EnterpriseIQ",
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)
app.add_exception_handler(Problem, show_problem)

for router in (health.router, auth.router, organizations.router, invitations.router):
    app.include_router(router, prefix="/api/v1")
