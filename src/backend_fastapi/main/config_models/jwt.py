from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class JWTConfig:
    private_key: str
    public_key: str
    algorithm: str
    access_token_expiration_seconds: int
    cookie_key_name: str
    https_only: bool
