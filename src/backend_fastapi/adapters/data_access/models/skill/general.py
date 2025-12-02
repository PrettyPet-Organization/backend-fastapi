import datetime as dt
from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend_fastapi.adapters.data_access.models.base import BaseORM
from backend_fastapi.domain.entities.skill.types_.id_ import SkillID


if TYPE_CHECKING:
    from backend_fastapi.adapters.data_access.models.user.general import UserORM


class SkillORM(BaseORM):
    __tablename__ = "skills"

    id: Mapped[SkillID] = mapped_column("skill_id", primary_key=True)

    name: Mapped[str]
    created_at: Mapped[dt.datetime]
    updated_at: Mapped[dt.datetime]

    users: Mapped[set[UserORM]] = relationship(
        "UserORM", secondary="users_skills", back_populates="skills"
    )
