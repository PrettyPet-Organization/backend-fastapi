import asyncio
import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import uvicorn
from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from backend_fastapi.adapters.http.routing import router as http_router
from backend_fastapi.main.config_models.logging import LoggingConfig
from backend_fastapi.main.config_models.uvicorn import UvicornConfig
from backend_fastapi.main.exception_handling import setup_exception_handlers
from backend_fastapi.main.ioc import AdaptersProvider, ApplicationProvider


IOC_CONTAINER = make_async_container(ApplicationProvider(), AdaptersProvider())
_app: FastAPI | None = None


def get_app() -> FastAPI:
    global _app
    if _app is not None:
        return _app

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:  # noqa: ARG001
        logger = logging.getLogger("dev")
        logger.info("🚀 Server started!")
        yield

    _app = FastAPI(
        title="PrettyPet API",
        description="API for PrettyPet platform - User management and projects",
        lifespan=lifespan,
    )
    _app.include_router(http_router, prefix="/api")

    setup_exception_handlers(_app)
    setup_dishka(IOC_CONTAINER, _app)
    return _app


async def run() -> None:
    uvicorn_config, logging_config = await asyncio.gather(
        IOC_CONTAINER.get(UvicornConfig), IOC_CONTAINER.get(LoggingConfig)
    )

    uvicorn.run(
        "run:get_app",
        factory=True,
        host=uvicorn_config.host,
        reload=uvicorn_config.reload,
        log_config=logging_config.dict_config,
    )


if __name__ == "__main__":
    asyncio.run(run())
