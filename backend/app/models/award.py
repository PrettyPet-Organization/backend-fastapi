from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import GUID, Base, TimestampMixin


class AwardType(Base, TimestampMixin):
    __tablename__ = "award_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text, default="")
    icon: Mapped[str] = mapped_column(String(64), default="trophy")
    tier: Mapped[str] = mapped_column(String(32), default="bronze")

    holders: Mapped[list[UserAward]] = relationship(back_populates="award_type")


class UserAward(Base, TimestampMixin):
    __tablename__ = "users_awards"
    __table_args__ = (UniqueConstraint("user_id", "award_type_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE")
    )
    award_type_id: Mapped[int] = mapped_column(
        ForeignKey("award_types.id", ondelete="CASCADE")
    )

    user: Mapped[User] = relationship(back_populates="awards")  # noqa: F821
    award_type: Mapped[AwardType] = relationship(
        back_populates="holders", lazy="joined"
    )
