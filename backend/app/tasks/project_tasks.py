import asyncio
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.enums import NotificationType, ProjectStatus
from app.models.project import Project
from app.models.user import User
from app.services.email import send_email
from app.services.notifications import notify
from app.tasks.celery_app import celery_app


async def _process() -> dict:
    now = datetime.now(UTC)
    deleted = 0
    reminders = 0

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Project).where(
                Project.status.in_(
                    [ProjectStatus.recruiting, ProjectStatus.draft]
                )
            )
        )
        projects = result.scalars().all()

        for project in projects:
            expires = project.placement_expires_at
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=UTC)

            if now >= expires:
                creator = await db.get(User, project.creator_id)
                project.status = ProjectStatus.expired
                await notify(
                    db,
                    project.creator_id,
                    NotificationType.project_expired,
                    title="Проект удалён по истечении срока размещения",
                    body=f"Проект «{project.title}» не был запущен в срок и снят с платформы.",
                )
                if creator is not None:
                    await send_email(
                        to=creator.email,
                        subject="Срок размещения проекта истёк",
                        body=(
                            f"Здравствуйте!\n\nПроект «{project.title}» не был запущен "
                            "в отведённые 15 дней и автоматически удалён с платформы."
                        ),
                    )
                await db.delete(project)
                deleted += 1
                continue

            time_left = expires - now
            if time_left <= timedelta(days=1) and not project.reminder_1d_sent:
                project.reminder_1d_sent = True
                await _send_reminder(db, project, days=1)
                reminders += 1
            elif time_left <= timedelta(days=2) and not project.reminder_2d_sent:
                project.reminder_2d_sent = True
                await _send_reminder(db, project, days=2)
                reminders += 1

        await db.commit()

    return {"deleted": deleted, "reminders": reminders}


async def _send_reminder(db, project: Project, days: int) -> None:
    creator = await db.get(User, project.creator_id)
    await notify(
        db,
        project.creator_id,
        NotificationType.project_expiring,
        title=f"До удаления проекта осталось {days} дн.",
        body=(
            f"Проект «{project.title}» будет удалён, если не начать его в срок. "
            f"Осталось {days} дн."
        ),
        link=f"/projects/{project.id}",
    )
    if creator is not None:
        send_to = creator.email
        await send_email(
            to=send_to,
            subject=f"Напоминание: запустите проект «{project.title}»",
            body=(
                f"Здравствуйте!\n\nДо автоматического удаления проекта "
                f"«{project.title}» осталось {days} дн. "
                "Запустите проект, чтобы он остался на платформе."
            ),
        )


@celery_app.task(name="app.tasks.project_tasks.process_project_lifecycle")
def process_project_lifecycle() -> dict:
    return asyncio.run(_process())
