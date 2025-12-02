from collections.abc import AsyncGenerator
from os import environ
from pathlib import Path

from dishka import (
    Provider,
    Scope,
    provide,  # pyright: ignore[reportUnknownVariableType]
)
from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from str2bool import str2bool_exc

from backend_fastapi.adapters.data_access.dao.user_dao import UserDAOImpl
from backend_fastapi.adapters.data_access.repositories.skill_repository import (
    SkillRepositoryImpl,
)
from backend_fastapi.adapters.data_access.repositories.user_repository import (
    UserRepositoryImpl,
)
from backend_fastapi.adapters.data_access.transaction_manager import (
    TransactionManagerImpl,
)
from backend_fastapi.adapters.http.v1.user.auth.jwt.service import JWTService
from backend_fastapi.application.auth.user_login_uc import UserLoginUseCase
from backend_fastapi.application.auth.user_register_uc import UserRegisterUseCase
from backend_fastapi.application.ports.dao.user_dao import UserDAO
from backend_fastapi.application.ports.repositories.skill_repository import (
    SkillRepository,
)
from backend_fastapi.application.ports.repositories.user_repository import (
    UserRepository,
)
from backend_fastapi.application.ports.transaction_manager import TransactionManager
from backend_fastapi.main.config_models.common import CommonConfig
from backend_fastapi.main.config_models.db import DatabaseConfig
from backend_fastapi.main.config_models.jwt import JWTConfig
from backend_fastapi.main.config_models.logging import LoggingConfig
from backend_fastapi.main.config_models.uvicorn import UvicornConfig


class ApplicationProvider(Provider):
    scope = Scope.REQUEST

    user_repository = provide(UserRepositoryImpl, provides=UserRepository)
    user_dao = provide(UserDAOImpl, provides=UserDAO)
    skill_repository = provide(SkillRepositoryImpl, provides=SkillRepository)
    transaction_manager = provide(TransactionManagerImpl, provides=TransactionManager)
    user_register_usecase = provide(UserRegisterUseCase)
    user_login_usecase = provide(UserLoginUseCase)


class AdaptersProvider(Provider):
    scope = Scope.APP

    @provide
    def get_db_config(self) -> DatabaseConfig:
        postgres_db = environ["POSTGRES_DB"]
        postgres_user = environ["POSTGRES_USER"]
        postgres_password = environ["POSTGRES_PASSWORD"]
        postgres_host = environ["POSTGRES_HOST"]
        postgres_internal_port = int(environ["POSTGRES_INTERNAL_PORT"])
        postgres_echo = str2bool_exc(environ["POSTGRES_ECHO"])
        postgres_pool_size = int(environ["POSTGRES_POOL_SIZE"])
        postgres_max_overflow = int(environ["POSTGRES_MAX_OVERFLOW"])

        db_url = URL.create(
            drivername="postgresql+psycopg",
            username=postgres_user,
            password=postgres_password,
            host=postgres_host,
            port=postgres_internal_port,
            database=postgres_db,
        )

        return DatabaseConfig(
            url=db_url,
            echo=postgres_echo,
            pool_size=postgres_pool_size,
            max_overflow=postgres_max_overflow,
        )

    @provide
    def get_uvicorn_config(self) -> UvicornConfig:
        uvicorn_host = environ["UVICORN_HOST"]
        uvicorn_reload = str2bool_exc(environ["UVICORN_RELOAD"])
        return UvicornConfig(host=uvicorn_host, reload=uvicorn_reload)

    @provide
    def get_common_config(self) -> CommonConfig:
        return CommonConfig(base_dir=Path(__file__).parent.parent.parent.parent)

    @provide
    def get_logging_config(self, common_config: CommonConfig) -> LoggingConfig:
        logs_dir = common_config.base_dir / "logs"

        # Create a directory if it doesn't exist
        Path(logs_dir).mkdir(parents=True, exist_ok=True)

        dict_config = {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
                },
                "json": {
                    "format": '{"timestamp": "%(asctime)s", "logger": "%(name)s", '
                    '"level": "%(levelname)s", "message": "%(message)s"}'
                },
            },
            "handlers": {
                "console": {"class": "logging.StreamHandler", "formatter": "default"},
                "file": {
                    "class": "logging.FileHandler",
                    "filename": logs_dir / "app.log",
                    "formatter": "json",
                },
            },
            "loggers": {
                "dev": {"handlers": ["console"], "level": "DEBUG", "propagate": False},
                "uvicorn": {
                    "handlers": ["console", "file"],
                    "level": "DEBUG",
                    "propagate": False,
                },
                "uvicorn.error": {
                    "handlers": ["console", "file"],
                    "level": "WARNING",
                    "propagate": False,
                },
                "uvicorn.access": {
                    "handlers": ["console", "file"],
                    "level": "DEBUG",
                    "propagate": False,
                },
            },
        }
        return LoggingConfig(logs_dir=logs_dir, dict_config=dict_config)

    @provide
    def get_jwt_config(self, common_config: CommonConfig) -> JWTConfig:
        private_key = (
            common_config.base_dir / "certificates" / "jwt-private.pem"
        ).read_text()

        public_key = (
            common_config.base_dir / "certificates" / "jwt-public.pem"
        ).read_text()

        algorithm = environ["USER_AUTH_JWT_ALGORITHM"]
        access_token_expiration_seconds = 900  # 15 minutes
        https_only = str2bool_exc(environ["USER_AUTH_JWT_HTTPS_ONLY"])

        return JWTConfig(
            private_key=private_key,
            public_key=public_key,
            algorithm=algorithm,
            cookie_key_name="access_token",
            access_token_expiration_seconds=access_token_expiration_seconds,
            https_only=https_only,
        )

    @provide
    def get_db_engine(self, db_config: DatabaseConfig) -> AsyncEngine:
        return create_async_engine(
            url=db_config.url,
            echo=db_config.echo,
            pool_size=db_config.pool_size,
            max_overflow=db_config.max_overflow,
        )

    @provide(scope=Scope.REQUEST)
    async def get_db_session(
        self, db_engine: AsyncEngine
    ) -> AsyncGenerator[AsyncSession]:
        async with AsyncSession(db_engine, expire_on_commit=False) as session:
            yield session

    @provide
    def get_jwt_service(self, jwt_config: JWTConfig) -> JWTService:
        return JWTService(
            private_key=jwt_config.private_key,
            public_key=jwt_config.public_key,
            algorithm=jwt_config.algorithm,
            cookie_key_name=jwt_config.cookie_key_name,
            access_token_expiration_seconds=jwt_config.access_token_expiration_seconds,
            https_only=jwt_config.https_only,
        )
