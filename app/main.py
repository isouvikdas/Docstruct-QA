from fastapi import FastAPI
from app.api import health, echo, auth, ask
from app.config import settings
from app.core.logging import setup_logging

setup_logging()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

app.include_router(health.router)
app.include_router(echo.router)
app.include_router(auth.router)
app.include_router(ask.router)


