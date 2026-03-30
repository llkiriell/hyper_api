import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, health
from app.core.config import get_settings
from app.core.logging_setup import configure_logging

_settings = get_settings()
configure_logging(_settings)

logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Aplicación iniciando (entorno=%s)", _settings.ENVIRONMENT)
    yield
    logger.info("Aplicación deteniendo")


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title="hyper_api",
        lifespan=lifespan,
    )

    origins = settings.cors_origins_list
    if origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    application.include_router(health.router)
    application.include_router(auth.router, prefix=settings.API_V1_PREFIX)
    return application


app = create_app()
