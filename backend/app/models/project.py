from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import GUID, Base, TimestampMixin
from app.models.enums import DevFormat, ProjectStatus, ProjectType


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, default="")
    project_type: Mapped[ProjectType] = mapped_column(default=ProjectType.basic)
    dev_format: Mapped[DevFormat | None] = mapped_column(nullable=True)
    status: Mapped[ProjectStatus] = mapped_column(default=ProjectStatus.recruiting)

    # Custom-project specific
    idea: Mapped[str | None] = mapped_column(Text, nullable=True)
    tech_spec: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Team size: exact (min == max) or range
    participants_min: Mapped[int] = mapped_column(Integer, default=2)
    participants_max: Mapped[int] = mapped_column(Integer, default=10)

    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deadline: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    # Auto-removal deadline if the project is not started in time
    placement_expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    reminder_2d_sent: Mapped[bool] = mapped_column(default=False)
    reminder_1d_sent: Mapped[bool] = mapped_column(default=False)

    creator_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE")
    )

    creator: Mapped[User] = relationship()  # noqa: F821
    role_slots: Mapped[list[ProjectRoleSlot]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    participants: Mapped[list[ProjectParticipant]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )

    @property
    def participants_count(self) -> int:
        return len(self.participants)

    @property
    def needed_count(self) -> int:
        return sum(slot.needed_count for slot in self.role_slots)


class ProjectRoleSlot(Base, TimestampMixin):
    __tablename__ = "projects_role_slots"
    __table_args__ = (UniqueConstraint("project_id", "role_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE")
    )
    role_name: Mapped[str] = mapped_column(String(64))
    needed_count: Mapped[int] = mapped_column(Integer, default=1)
    filled_count: Mapped[int] = mapped_column(Integer, default=0)

    project: Mapped[Project] = relationship(back_populates="role_slots")

    @property
    def available_count(self) -> int:
        return max(self.needed_count - self.filled_count, 0)


class ProjectParticipant(Base, TimestampMixin):
    __tablename__ = "projects_participants"
    __table_args__ = (UniqueConstraint("project_id", "user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE")
    )
    role_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_author: Mapped[bool] = mapped_column(default=False)

    project: Mapped[Project] = relationship(back_populates="participants")
    user: Mapped[User] = relationship(lazy="joined")  # noqa: F821
