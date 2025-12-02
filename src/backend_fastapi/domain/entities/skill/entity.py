import datetime as dt
from dataclasses import dataclass

from backend_fastapi.domain.entities.skill.types_.id_ import SkillID
from backend_fastapi.domain.entities.skill.value_objects.name import SkillName


@dataclass
class DomainSkill:
    id_: SkillID

    name: SkillName
    created_at: dt.datetime
    updated_at: dt.datetime
