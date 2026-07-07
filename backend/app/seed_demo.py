import asyncio
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.enums import (
    AccountType,
    DevFormat,
    PlatformRoleName,
    ProjectStatus,
    ProjectType,
)
from app.models.project import Project, ProjectParticipant, ProjectRoleSlot
from app.models.user import PlatformRole, User, UserPlatformRole

logger = logging.getLogger("prettypet.seed")


async def _user(db, email, username, account_type=AccountType.individual) -> User:
    user = await db.scalar(select(User).where(User.email == email))
    if user:
        return user
    user = User(
        email=email,
        password_hash=hash_password("demo12345"),
        username=username,
        account_type=account_type,
        full_name=username.title(),
        bio="Демо-пользователь PrettyPet",
        stack="Python, Vue",
        balance_stars=5,
    )
    db.add(user)
    await db.flush()
    role = await db.scalar(
        select(PlatformRole).where(PlatformRole.name == PlatformRoleName.user)
    )
    db.add(UserPlatformRole(user_id=user.id, role_id=role.id))
    return user


async def main() -> None:
    async with AsyncSessionLocal() as db:
        alice = await _user(db, "alice@example.com", "alice")
        bob = await _user(db, "bob@example.com", "bob")
        acme = await _user(
            db, "hr@acme-demo.com", "acme_corp", AccountType.legal
        )

        now = datetime.now(UTC)
        existing = await db.scalar(select(Project.id))
        if existing is None:
            p1 = Project(
                title="Трекер привычек с геймификацией",
                description=(
                    "Базовый проект для практики командной разработки веб-приложения "
                    "на Vue + FastAPI."
                ),
                project_type=ProjectType.basic,
                dev_format=DevFormat.with_ai,
                status=ProjectStatus.recruiting,
                participants_min=3,
                participants_max=6,
                start_date=now + timedelta(days=10),
                placement_expires_at=now + timedelta(days=10),
                creator_id=alice.id,
            )
            db.add(p1)
            await db.flush()
            db.add_all(
                [
                    ProjectRoleSlot(
                        project_id=p1.id, role_name="Frontend", needed_count=2
                    ),
                    ProjectRoleSlot(
                        project_id=p1.id, role_name="Backend", needed_count=2
                    ),
                    ProjectRoleSlot(
                        project_id=p1.id, role_name="Designer", needed_count=1
                    ),
                    ProjectParticipant(
                        project_id=p1.id, user_id=alice.id, is_author=True
                    ),
                ]
            )

            p2 = Project(
                title="Маркетплейс для локальных мастеров",
                description="Кастомный проект с собственной идеей и ТЗ от автора.",
                project_type=ProjectType.custom,
                status=ProjectStatus.recruiting,
                idea="Платформа, соединяющая локальных мастеров и заказчиков.",
                tech_spec="MVP: каталог, профили мастеров, заявки, чат.",
                participants_min=4,
                participants_max=8,
                start_date=now + timedelta(days=7),
                placement_expires_at=now + timedelta(days=7),
                creator_id=bob.id,
            )
            db.add(p2)
            await db.flush()
            db.add_all(
                [
                    ProjectRoleSlot(
                        project_id=p2.id, role_name="Fullstack", needed_count=3
                    ),
                    ProjectRoleSlot(
                        project_id=p2.id, role_name="Designer", needed_count=1
                    ),
                    ProjectParticipant(
                        project_id=p2.id,
                        user_id=bob.id,
                        role_name="Автор",
                        is_author=True,
                    ),
                ]
            )

        await db.commit()
        logger.info("Demo data seeded (acme=%s)", acme.username)


if __name__ == "__main__":
    asyncio.run(main())
