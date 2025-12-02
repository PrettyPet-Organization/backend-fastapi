from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UvicornConfig:
    host: str
    reload: bool
