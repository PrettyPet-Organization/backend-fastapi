from typing import Protocol

from backend_fastapi.domain.entities.user.entity import DomainUser
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail


class UserRepository(Protocol):
    async def exists_with_email(self, email: UserEmail) -> bool: ...
    def add(self, domain_user: DomainUser) -> None: ...
