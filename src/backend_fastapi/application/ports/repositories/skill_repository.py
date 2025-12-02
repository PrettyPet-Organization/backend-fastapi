from collections.abc import Set as AbstractSet
from typing import Protocol

from backend_fastapi.domain.entities.skill.types_.id_ import SkillID


class SkillRepository(Protocol):
    async def exclude_existent_ids(
        self, ids: AbstractSet[SkillID]
    ) -> AbstractSet[SkillID]: ...
