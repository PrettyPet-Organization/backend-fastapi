from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.enums import (
    PlatformRoleName,
    ProjectStatus,
    ProjectType,
    StarTxnReason,
)
from app.models.project import Project, ProjectParticipant, ProjectRoleSlot
from app.models.user import PlatformRole, User, UserPlatformRole
from app.schemas.project import ProjectCreate
from app.services.awards import check_user_awards
from app.services.mailer import queue_email
from app.services.monetization import InsufficientStarsError, adjust_stars


async def _ensure_creator_role(db: AsyncSession, user: User) -> None:
    has_role = any(r.role.name == PlatformRoleName.creator for r in user.roles)
    if has_role:
        return
    role = await db.scalar(
        select(PlatformRole).where(PlatformRole.name == PlatformRoleName.creator)
    )
    if role is None:
        role = PlatformRole(name=PlatformRoleName.creator)
        db.add(role)
        await db.flush()
    db.add(UserPlatformRole(user_id=user.id, role_id=role.id))


async def create_project(
    db: AsyncSession, user: User, payload: ProjectCreate
) -> Project:
    now = datetime.now(UTC)
    start = payload.start_date
    if start.tzinfo is None:
        start = start.replace(tzinfo=UTC)

    if start <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата старта должна быть в будущем",
        )
    max_start = now + timedelta(days=settings.project_max_start_offset_days)
    if start > max_start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Дата старта не может быть позже, чем через "
                f"{settings.project_max_start_offset_days} дней"
            ),
        )

    try:
        await adjust_stars(
            db,
            user,
            -settings.cost_create_project,
            StarTxnReason.create_project,
            note="Создание проекта",
        )
    except InsufficientStarsError as exc:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=(
                f"Недостаточно звёзд. Нужно {exc.required}, "
                f"у вас {exc.available}."
            ),
        ) from exc

    dev_format = (
        payload.dev_format if payload.project_type == ProjectType.basic else None
    )

    project = Project(
        title=payload.title,
        description=payload.description,
        project_type=payload.project_type,
        dev_format=dev_format,
        status=ProjectStatus.recruiting,
        idea=payload.idea if payload.project_type == ProjectType.custom else None,
        tech_spec=payload.tech_spec if payload.project_type == ProjectType.custom else None,
        participants_min=payload.participants_min,
        participants_max=payload.participants_max,
        start_date=start,
        placement_expires_at=start,
        creator_id=user.id,
    )
    db.add(project)
    await db.flush()

    for slot in payload.role_slots:
        db.add(
            ProjectRoleSlot(
                project_id=project.id,
                role_name=slot.role_name,
                needed_count=slot.needed_count,
                filled_count=0,
            )
        )

    db.add(
        ProjectParticipant(
            project_id=project.id,
            user_id=user.id,
            role_name="Автор" if payload.project_type == ProjectType.custom else None,
            is_author=True,
        )
    )

    await _ensure_creator_role(db, user)
    await db.flush()
    await check_user_awards(db, user)
    await db.commit()

    queue_email(
        to=user.email,
        subject=f"Проект «{project.title}» создан",
        body=(
            f"Здравствуйте, {user.username}!\n\n"
            f"Ваш проект «{project.title}» успешно опубликован на PrettyPet. "
            f"Запустите его до {start:%d.%m.%Y %H:%M}, иначе он будет автоматически "
            "удалён. Мы напомним вам за 2 дня и за 1 день до истечения срока."
        ),
    )
    return project
