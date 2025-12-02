from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_fastapi.adapters.data_access.models.user.general import UserORM
from backend_fastapi.application.ports.dao.user_dao import UserDAO
from backend_fastapi.domain.entities.user.types_.id_ import UserID
from backend_fastapi.domain.entities.user.types_.password_hash import UserPasswordHash
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail


class UserDAOImpl(UserDAO):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def exists_with_email(self, email: UserEmail) -> bool:
        stmt = select(exists().where(UserORM.email == email.value))
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_id_and_password_by_email(
        self, email: UserEmail
    ) -> tuple[UserID, UserPasswordHash] | None:
        stmt = (
            select(UserORM.id, UserORM.password_hash)
            .where(UserORM.email == email.value)
            .limit(1)
        )
        result = (await self._session.execute(stmt)).one_or_none()
        if result is None:
            return None
        return result.t
