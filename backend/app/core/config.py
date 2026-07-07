from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    environment: str = "development"

    # Database
    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_user: str = "prettypet"
    pg_password: str = "prettypet"
    pg_database: str = "prettypet"

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    # Security
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    algorithm: str = "HS256"

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_root_user: str = "minioadmin"
    minio_root_password: str = "minioadmin"
    minio_bucket: str = "prettypet"
    minio_secure: bool = False
    minio_public_url: str = "http://localhost:9000"

    # Email
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_tls: bool = False
    email_from: str = "no-reply@prettypet.local"

    # Monetization
    signup_bonus_stars: int = 3
    cost_create_project: int = 2
    cost_join_project: int = 1
    star_price_rub: int = 500

    # Projects
    project_max_start_offset_days: int = 15

    # CORS
    frontend_origin: str = "http://localhost:5173"

    # First moderator seed
    first_moderator_email: str = "admin@example.com"
    first_moderator_password: str = "admin12345"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}"
        )

    @property
    def sync_database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_database}"
        )

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
