from __future__ import annotations

import datetime as dt

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend_fastapi.adapters.data_access.models.base import BaseORM
from backend_fastapi.adapters.data_access.models.skill.general import SkillORM
from backend_fastapi.domain.entities.skill.types_.id_ import SkillID
from backend_fastapi.domain.entities.user.types_.id_ import UserID
from backend_fastapi.domain.entities.user.types_.password_hash import UserPasswordHash


class UserORM(BaseORM):
    __tablename__ = "users"

    id: Mapped[UserID] = mapped_column("user_id", primary_key=True)

    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[UserPasswordHash]
    name: Mapped[str]
    stars_balance: Mapped[int]
    created_at: Mapped[dt.datetime]
    updated_at: Mapped[dt.datetime]
    is_active: Mapped[bool]

    photo_url: Mapped[str | None]
    birth_date: Mapped[dt.date | None]
    bio: Mapped[str | None]
    city: Mapped[str | None]

    skills: Mapped[set[SkillORM]] = relationship(
        secondary="users_skills", back_populates="users"
    )


class UserSkillORM(BaseORM):
    __tablename__ = "users_skills"

    user_id: Mapped[UserID] = mapped_column(
        ForeignKey("users.user_id"), primary_key=True
    )
    skill_id: Mapped[SkillID] = mapped_column(
        ForeignKey("skills.skill_id"), primary_key=True
    )
    is_primary: Mapped[bool]
