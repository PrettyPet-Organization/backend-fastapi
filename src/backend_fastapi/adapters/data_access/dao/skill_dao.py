from collections.abc import Set as AbstractSet

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_fastapi.adapters.data_access.models.skill.general import SkillORM
from backend_fastapi.application.ports.dao.skill_dao import SkillDAO
from backend_fastapi.domain.entities.skill.types_.id_ import SkillID


class SkillDAOImpl(SkillDAO):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def exclude_existent_ids(
        self, ids: AbstractSet[SkillID]
    ) -> AbstractSet[SkillID]:
        stmt = select(SkillORM.id).where(SkillORM.id.in_(ids))
        existent_ids = set(await self._session.scalars(stmt))
        return ids - existent_ids
