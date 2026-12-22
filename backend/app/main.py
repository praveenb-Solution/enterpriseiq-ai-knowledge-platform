from fastapi import FastAPI

from app.api import auth, health

app = FastAPI(
    title="EnterpriseIQ",
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
