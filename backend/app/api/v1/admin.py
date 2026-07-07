import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.core.deps import CurrentUser, DbSession, require_admin
from app.models.enums import StarTxnReason
from app.models.news import News
from app.models.project import Project
from app.models.user import User
from app.schemas.misc import (
    AdminUserOut,
    NewsCreate,
    NewsOut,
    NewsUpdate,
)
from app.schemas.project import ProjectShort
from app.services.monetization import adjust_stars

router = APIRouter(
    prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)]
)


@router.get("/users", response_model=list[AdminUserOut])
async def list_users(db: DbSession) -> list[User]:
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    return list(result.scalars().all())


@router.post("/users/{user_id}/active", response_model=AdminUserOut)
async def set_active(
    user_id: uuid.UUID, is_active: bool, db: DbSession
) -> User:
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    user.is_active = is_active
    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: uuid.UUID, db: DbSession) -> None:
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    await db.delete(user)
    await db.commit()


@router.post("/users/{user_id}/stars", response_model=AdminUserOut)
async def adjust_user_stars(
    user_id: uuid.UUID, amount: int, db: DbSession
) -> User:
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    await adjust_stars(
        db, user, amount, StarTxnReason.admin_adjust, note="Корректировка администратором"
    )
    await db.commit()
    await db.refresh(user)
    return user


@router.get("/projects", response_model=list[ProjectShort])
async def list_all_projects(db: DbSession) -> list[ProjectShort]:
    from sqlalchemy.orm import selectinload

    result = await db.execute(
        select(Project)
        .options(
            selectinload(Project.role_slots), selectinload(Project.participants)
        )
        .order_by(Project.created_at.desc())
    )
    return [ProjectShort.model_validate(p) for p in result.scalars().unique().all()]


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_project(project_id: int, db: DbSession) -> None:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")
    await db.delete(project)
    await db.commit()


@router.get("/news", response_model=list[NewsOut])
async def list_all_news(db: DbSession) -> list[News]:
    result = await db.execute(select(News).order_by(News.created_at.desc()))
    return list(result.scalars().all())


@router.post("/news", response_model=NewsOut, status_code=status.HTTP_201_CREATED)
async def create_news(
    payload: NewsCreate, current: CurrentUser, db: DbSession
) -> News:
    news = News(**payload.model_dump(), author_id=current.id)
    db.add(news)
    await db.commit()
    await db.refresh(news)
    return news


@router.patch("/news/{news_id}", response_model=NewsOut)
async def update_news(
    news_id: int, payload: NewsUpdate, db: DbSession
) -> News:
    news = await db.get(News, news_id)
    if news is None:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(news, key, value)
    await db.commit()
    await db.refresh(news)
    return news


@router.delete("/news/{news_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_news(news_id: int, db: DbSession) -> None:
    news = await db.get(News, news_id)
    if news is None:
        raise HTTPException(status_code=404, detail="Новость не найдена")
    await db.delete(news)
    await db.commit()
