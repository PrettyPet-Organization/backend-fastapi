from fastapi import APIRouter
from sqlalchemy import select

from app.core.config import settings
from app.core.deps import CurrentUser, DbSession
from app.models.enums import StarTxnReason
from app.models.monetization import StarTransaction
from app.schemas.misc import BalanceOut, PurchaseRequest, StarTransactionOut
from app.services.monetization import adjust_stars

router = APIRouter(prefix="/billing", tags=["billing"])


@router.get("/balance", response_model=BalanceOut)
async def get_balance(current: CurrentUser) -> BalanceOut:
    return BalanceOut(
        balance_stars=current.balance_stars, star_price_rub=settings.star_price_rub
    )


@router.get("/transactions", response_model=list[StarTransactionOut])
async def transactions(
    current: CurrentUser, db: DbSession
) -> list[StarTransaction]:
    result = await db.execute(
        select(StarTransaction)
        .where(StarTransaction.user_id == current.id)
        .order_by(StarTransaction.created_at.desc())
        .limit(100)
    )
    return list(result.scalars().all())


@router.post("/purchase", response_model=BalanceOut)
async def purchase(
    payload: PurchaseRequest, current: CurrentUser, db: DbSession
) -> BalanceOut:
    """Mock purchase: in production this would be confirmed by a payment gateway
    webhook. Here we credit stars immediately."""
    await adjust_stars(
        db,
        current,
        payload.amount,
        StarTxnReason.purchase,
        note=f"Покупка {payload.amount} звёзд (mock)",
    )
    await db.commit()
    await db.refresh(current)
    return BalanceOut(
        balance_stars=current.balance_stars, star_price_rub=settings.star_price_rub
    )
