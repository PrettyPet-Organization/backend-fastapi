from typing import Protocol

from backend_fastapi.domain.entities.user.entity import DomainUser


class UserRepository(Protocol):
    def add(self, domain_user: DomainUser) -> None: ...
