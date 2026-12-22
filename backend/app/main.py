from fastapi import FastAPI

from app.api import auth, health, organizations

app = FastAPI(
    title="EnterpriseIQ",
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

for router in (health.router, auth.router, organizations.router):
    app.include_router(router, prefix="/api/v1")
