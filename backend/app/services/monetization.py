from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import StarTxnReason
from app.models.monetization import StarTransaction
from app.models.user import User


class InsufficientStarsError(Exception):
    def __init__(self, required: int, available: int) -> None:
        self.required = required
        self.available = available
        super().__init__("Недостаточно звёзд")


async def adjust_stars(
    db: AsyncSession,
    user: User,
    amount: int,
    reason: StarTxnReason,
    note: str | None = None,
) -> StarTransaction:
    """Apply a star delta to the user and record a ledger entry.

    Positive ``amount`` credits, negative debits. Raises if it would go negative.
    """
    new_balance = user.balance_stars + amount
    if new_balance < 0:
        raise InsufficientStarsError(required=-amount, available=user.balance_stars)

    user.balance_stars = new_balance
    txn = StarTransaction(
        user_id=user.id,
        amount=amount,
        balance_after=new_balance,
        reason=reason,
        note=note,
    )
    db.add(txn)
    return txn
