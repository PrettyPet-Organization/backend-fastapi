from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import GUID, Base, TimestampMixin
from app.models.enums import StarTxnReason


class StarTransaction(Base, TimestampMixin):
    __tablename__ = "star_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE")
    )
    amount: Mapped[int] = mapped_column(Integer)  # positive = credit, negative = debit
    balance_after: Mapped[int] = mapped_column(Integer)
    reason: Mapped[StarTxnReason] = mapped_column()
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
