from fastapi import APIRouter
from sqlalchemy import select

from app.core.deps import DbSession
from app.models.award import AwardType
from app.schemas.user import AwardOut

router = APIRouter(tags=["awards"])


@router.get("/awards", response_model=list[AwardOut])
async def list_awards(db: DbSession) -> list[AwardOut]:
    result = await db.execute(select(AwardType).order_by(AwardType.id))
    return [
        AwardOut(
            code=a.code,
            title=a.title,
            description=a.description,
            icon=a.icon,
            tier=a.tier,
        )
        for a in result.scalars().all()
    ]
