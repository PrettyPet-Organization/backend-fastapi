from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_fastapi.adapters.data_access.models.user.general import (
    UserORM,
    UserSkillORM,
)
from backend_fastapi.application.ports.repositories.user_repository import (
    UserRepository,
)
from backend_fastapi.domain.entities.user.entity import DomainUser
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail


class UserRepositoryImpl(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def exists_with_email(self, email: UserEmail) -> bool:
        stmt = select(exists().where(UserORM.email == email.value))
        result = await self._session.execute(stmt)
        return result.scalar_one()

    def add(self, domain_user: DomainUser) -> None:
        user_orm = UserORM(
            id=domain_user.id_,
            email=domain_user.email.value,
            password_hash=domain_user.password_hash,
            name=domain_user.name.value,
            stars_balance=domain_user.stars_balance.value,
            photo_url=domain_user.photo_url.value if domain_user.photo_url else None,
            bio=domain_user.bio.value if domain_user.bio else None,
            city=domain_user.city,
            created_at=domain_user.created_at,
            updated_at=domain_user.updated_at,
            is_active=domain_user.is_active,
        )

        self._session.add_all(
            (
                user_orm,
                *(
                    UserSkillORM(
                        user_id=domain_user.id_,
                        skill_id=skill_id,
                        is_primary=is_primary,
                    )
                    for skill_id, is_primary in domain_user.get_skills().items()
                ),
            )
        )
