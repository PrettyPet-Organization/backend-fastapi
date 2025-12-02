import datetime as dt
from typing import Any, Literal
from uuid import UUID

import jwt
from fastapi import Response


class JWTService:
    def __init__(
        self,
        private_key: str,
        public_key: str,
        algorithm: str,
        cookie_key_name: str,
        access_token_expiration_seconds: int,
        *,
        https_only: bool,
    ) -> None:
        self._private_key = private_key
        self._public_key = public_key
        self._algorithm = algorithm
        self._cookie_key_name = cookie_key_name
        self._access_token_expiration_seconds = access_token_expiration_seconds
        self._https_only = https_only

    def generate_token(
        self,
        user_id: UUID,
        created_at: dt.datetime,
        token_type: Literal["access"] = "access",
    ) -> str:
        return jwt.encode(
            {
                "sub": str(user_id),
                "exp": created_at
                + dt.timedelta(seconds=self._access_token_expiration_seconds),
                "type": token_type,
                "iat": created_at,
            },
            self._private_key,
            self._algorithm,
        )

    def set_jwt_cookie(self, encoded_jwt: str, response: Response) -> None:
        response.set_cookie(
            key=self._cookie_key_name,
            value=encoded_jwt,
            secure=self._https_only,
            httponly=True,
        )

    def decode_token(self, encoded_jwt: str) -> Any:
        return jwt.decode(encoded_jwt, self._public_key, algorithms=(self._algorithm,))
