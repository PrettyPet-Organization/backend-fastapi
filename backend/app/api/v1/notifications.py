from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select, update

from app.core.deps import CurrentUser, DbSession
from app.models.notification import Notification
from app.schemas.misc import NotificationOut

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
async def list_notifications(
    current: CurrentUser, db: DbSession
) -> list[Notification]:
    result = await db.execute(
        select(Notification)
        .where(Notification.user_id == current.id)
        .order_by(Notification.created_at.desc())
        .limit(100)
    )
    return list(result.scalars().all())


@router.get("/unread-count")
async def unread_count(current: CurrentUser, db: DbSession) -> dict[str, int]:
    count = await db.scalar(
        select(func.count(Notification.id)).where(
            Notification.user_id == current.id,
            Notification.is_read.is_(False),
        )
    )
    return {"count": count or 0}


@router.post("/{notification_id}/read", response_model=NotificationOut)
async def mark_read(
    notification_id: int, current: CurrentUser, db: DbSession
) -> Notification:
    notification = await db.get(Notification, notification_id)
    if notification is None or notification.user_id != current.id:
        raise HTTPException(status_code=404, detail="Уведомление не найдено")
    notification.is_read = True
    await db.commit()
    await db.refresh(notification)
    return notification


@router.post("/read-all")
async def mark_all_read(current: CurrentUser, db: DbSession) -> dict[str, str]:
    await db.execute(
        update(Notification)
        .where(Notification.user_id == current.id)
        .values(is_read=True)
    )
    await db.commit()
    return {"detail": "ok"}
