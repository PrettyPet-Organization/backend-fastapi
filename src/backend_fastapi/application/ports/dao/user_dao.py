from typing import Protocol

from backend_fastapi.domain.entities.user.types_.id_ import UserID
from backend_fastapi.domain.entities.user.types_.password_hash import UserPasswordHash
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail


class UserDAO(Protocol):
    async def exists_with_email(self, email: UserEmail) -> bool: ...
    async def get_id_and_password_by_email(
        self, email: UserEmail
    ) -> tuple[UserID, UserPasswordHash] | None: ...
