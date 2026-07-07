import asyncio
import logging

from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal, engine
from app.core.security import hash_password
from app.models import Base
from app.models.enums import PlatformRoleName
from app.models.user import PlatformRole, Skill, User, UserPlatformRole
from app.services.awards import ensure_award_catalog, grant_award

logger = logging.getLogger("prettypet.init")

DEFAULT_SKILLS = [
    "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java", "C#", "C++",
    "Vue", "React", "Angular", "Node.js", "FastAPI", "Django", "Flask",
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "Docker", "Kubernetes",
    "DevOps", "UI/UX Design", "Figma", "QA", "Machine Learning", "Data Science",
    "Product Management", "Project Management",
]

ROLE_DESCRIPTIONS = {
    PlatformRoleName.moderator: "Полный доступ ко всем возможностям платформы",
    PlatformRoleName.developer: "Доступ к админ-панели с ограниченными правами",
    PlatformRoleName.user: "Обычный пользователь платформы",
    PlatformRoleName.creator: "Создатель проектов",
    PlatformRoleName.legal: "Юридическое лицо",
}


async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def seed_roles(db) -> None:
    existing = {
        name for (name,) in (await db.execute(select(PlatformRole.name))).all()
    }
    for role_name in PlatformRoleName:
        if role_name not in existing:
            db.add(
                PlatformRole(
                    name=role_name, description=ROLE_DESCRIPTIONS.get(role_name)
                )
            )
    await db.flush()


async def seed_skills(db) -> None:
    existing = {name for (name,) in (await db.execute(select(Skill.name))).all()}
    for name in DEFAULT_SKILLS:
        if name not in existing:
            db.add(Skill(name=name))
    await db.flush()


async def seed_moderator(db) -> None:
    email = settings.first_moderator_email
    user = await db.scalar(select(User).where(User.email == email))
    if user is not None:
        return
    user = User(
        email=email,
        password_hash=hash_password(settings.first_moderator_password),
        username="moderator",
        balance_stars=999,
    )
    db.add(user)
    await db.flush()
    mod_role = await db.scalar(
        select(PlatformRole).where(PlatformRole.name == PlatformRoleName.moderator)
    )
    user_role = await db.scalar(
        select(PlatformRole).where(PlatformRole.name == PlatformRoleName.user)
    )
    db.add(UserPlatformRole(user_id=user.id, role_id=mod_role.id))
    db.add(UserPlatformRole(user_id=user.id, role_id=user_role.id))
    await grant_award(db, user, "welcome")
    logger.info("Created first moderator: %s", email)


def ensure_storage() -> None:
    try:
        from app.services.storage import ensure_bucket

        ensure_bucket()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not ensure MinIO bucket: %s", exc)


async def main() -> None:
    await create_tables()
    async with AsyncSessionLocal() as db:
        await seed_roles(db)
        await seed_skills(db)
        await ensure_award_catalog(db)
        await seed_moderator(db)
        await db.commit()
    ensure_storage()
    logger.info("Initial data ready")


if __name__ == "__main__":
    asyncio.run(main())
