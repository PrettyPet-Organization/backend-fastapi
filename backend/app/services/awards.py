import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.award import AwardType, UserAward
from app.models.enums import NotificationType
from app.models.project import Project, ProjectParticipant
from app.models.user import User
from app.services.notifications import notify
from app.services.profile import compute_profile_completion

# Catalog of all awards available on the platform.
AWARD_CATALOG: list[dict] = [
    {
        "code": "welcome",
        "title": "Добро пожаловать",
        "description": "Вы зарегистрировались на PrettyPet",
        "icon": "trophy",
        "tier": "bronze",
    },
    {
        "code": "profile_complete",
        "title": "Заполненный профиль",
        "description": "Профиль заполнен на 100%",
        "icon": "medal",
        "tier": "gold",
    },
    {
        "code": "first_project",
        "title": "Первый проект",
        "description": "Вы создали свой первый проект",
        "icon": "rocket",
        "tier": "silver",
    },
    {
        "code": "first_join",
        "title": "Командный игрок",
        "description": "Вы вступили в свой первый проект",
        "icon": "handshake",
        "tier": "bronze",
    },
    {
        "code": "creator_pro",
        "title": "Идейный вдохновитель",
        "description": "Создано 5 проектов",
        "icon": "crown",
        "tier": "gold",
    },
    {
        "code": "team_veteran",
        "title": "Ветеран команд",
        "description": "Участие в 5 проектах",
        "icon": "shield",
        "tier": "gold",
    },
]


async def ensure_award_catalog(db: AsyncSession) -> None:
    existing = {
        code
        for (code,) in (await db.execute(select(AwardType.code))).all()
    }
    for item in AWARD_CATALOG:
        if item["code"] not in existing:
            db.add(AwardType(**item))
    await db.flush()


async def _grant(db: AsyncSession, user: User, code: str) -> bool:
    award_type = (
        await db.execute(select(AwardType).where(AwardType.code == code))
    ).scalar_one_or_none()
    if award_type is None:
        return False
    already = (
        await db.execute(
            select(UserAward).where(
                UserAward.user_id == user.id,
                UserAward.award_type_id == award_type.id,
            )
        )
    ).scalar_one_or_none()
    if already is not None:
        return False
    db.add(UserAward(user_id=user.id, award_type_id=award_type.id))
    await notify(
        db,
        user.id,
        NotificationType.award_earned,
        title=f"Новая награда: {award_type.title}",
        body=award_type.description,
        link="/profile",
    )
    return True


async def grant_award(db: AsyncSession, user: User, code: str) -> bool:
    return await _grant(db, user, code)


async def check_user_awards(db: AsyncSession, user: User) -> list[str]:
    """Re-evaluate activity based awards for a user. Returns granted codes."""
    granted: list[str] = []

    if compute_profile_completion(user) >= 100:
        if await _grant(db, user, "profile_complete"):
            granted.append("profile_complete")

    created = await _count_created(db, user.id)
    if created >= 1 and await _grant(db, user, "first_project"):
        granted.append("first_project")
    if created >= 5 and await _grant(db, user, "creator_pro"):
        granted.append("creator_pro")

    joined = await _count_joined(db, user.id)
    if joined >= 1 and await _grant(db, user, "first_join"):
        granted.append("first_join")
    if joined >= 5 and await _grant(db, user, "team_veteran"):
        granted.append("team_veteran")

    return granted


async def _count_created(db: AsyncSession, user_id: uuid.UUID) -> int:
    return (
        await db.execute(
            select(func.count(Project.id)).where(Project.creator_id == user_id)
        )
    ).scalar_one()


async def _count_joined(db: AsyncSession, user_id: uuid.UUID) -> int:
    return (
        await db.execute(
            select(func.count(ProjectParticipant.id)).where(
                ProjectParticipant.user_id == user_id,
                ProjectParticipant.is_author.is_(False),
            )
        )
    ).scalar_one()
