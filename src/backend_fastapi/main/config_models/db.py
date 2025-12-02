from dataclasses import dataclass

from sqlalchemy import URL


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    url: URL
    echo: bool
    pool_size: int
    max_overflow: int
