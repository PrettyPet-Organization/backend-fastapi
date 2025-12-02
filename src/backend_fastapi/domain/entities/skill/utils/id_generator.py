from uuid import uuid7

from backend_fastapi.domain.entities.skill.types_.id_ import SkillID


def generate_skill_id() -> SkillID:
    return SkillID(uuid7())
