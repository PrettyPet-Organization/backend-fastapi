from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.core.deps import DbSession
from app.models.news import News
from app.schemas.misc import NewsOut

router = APIRouter(tags=["news"])


@router.get("/news", response_model=list[NewsOut])
async def list_news(db: DbSession) -> list[News]:
    result = await db.execute(
        select(News)
        .where(News.is_published.is_(True))
        .order_by(News.created_at.desc())
    )
    return list(result.scalars().all())


@router.get("/news/{news_id}", response_model=NewsOut)
async def get_news(news_id: int, db: DbSession) -> News:
    news = await db.get(News, news_id)
    if news is None or not news.is_published:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    return news
