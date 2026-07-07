from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.application import Application, Conversation, Message
from app.models.enums import (
    ApplicationStatus,
    MessageType,
    NotificationType,
    PlatformRoleName,
    ProjectStatus,
    StarTxnReason,
)
from app.models.project import Project, ProjectParticipant, ProjectRoleSlot
from app.models.user import User
from app.schemas.application import ApplicationCreate
from app.services.awards import check_user_awards
from app.services.mailer import queue_email
from app.services.monetization import InsufficientStarsError, adjust_stars
from app.services.notifications import notify


async def apply_to_project(
    db: AsyncSession, applicant: User, project_id: int, payload: ApplicationCreate
) -> Application:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")
    if project.status != ProjectStatus.recruiting:
        raise HTTPException(
            status_code=400, detail="Проект не принимает заявки"
        )
    if project.creator_id == applicant.id:
        raise HTTPException(
            status_code=400, detail="Нельзя подать заявку в собственный проект"
        )

    already_participant = await db.scalar(
        select(ProjectParticipant).where(
            ProjectParticipant.project_id == project_id,
            ProjectParticipant.user_id == applicant.id,
        )
    )
    if already_participant:
        raise HTTPException(status_code=400, detail="Вы уже участвуете в проекте")

    pending = await db.scalar(
        select(Application).where(
            Application.project_id == project_id,
            Application.applicant_id == applicant.id,
            Application.status == ApplicationStatus.pending,
        )
    )
    if pending:
        raise HTTPException(status_code=400, detail="Заявка уже отправлена")

    if payload.role_name:
        slot = await db.scalar(
            select(ProjectRoleSlot).where(
                ProjectRoleSlot.project_id == project_id,
                ProjectRoleSlot.role_name == payload.role_name,
            )
        )
        if slot is None or slot.available_count <= 0:
            raise HTTPException(
                status_code=400, detail="Нет свободных слотов для этой роли"
            )

    try:
        await adjust_stars(
            db,
            applicant,
            -settings.cost_join_project,
            StarTxnReason.join_project,
            note=f"Заявка в проект «{project.title}»",
        )
    except InsufficientStarsError as exc:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=(
                f"Недостаточно звёзд для участия. Нужно {exc.required}, "
                f"у вас {exc.available}."
            ),
        ) from exc

    application = Application(
        project_id=project_id,
        applicant_id=applicant.id,
        role_name=payload.role_name,
        cover_letter=payload.cover_letter,
        cv_url=payload.cv_url or applicant.cv_url,
        status=ApplicationStatus.pending,
    )
    db.add(application)
    await db.flush()

    conversation = Conversation(
        application_id=application.id,
        project_id=project_id,
        author_id=project.creator_id,
        applicant_id=applicant.id,
    )
    db.add(conversation)
    await db.flush()

    db.add(
        Message(
            conversation_id=conversation.id,
            sender_id=None,
            message_type=MessageType.system,
            body=(
                f"Заявка на участие в проекте «{project.title}» отправлена. "
                "Здесь вы можете обсудить детали."
            ),
        )
    )
    if payload.cover_letter:
        db.add(
            Message(
                conversation_id=conversation.id,
                sender_id=applicant.id,
                message_type=MessageType.text,
                body=payload.cover_letter,
            )
        )

    await notify(
        db,
        project.creator_id,
        NotificationType.application_received,
        title="Новая заявка на проект",
        body=f"{applicant.username} хочет присоединиться к «{project.title}».",
        link=f"/projects/{project_id}",
    )

    await db.commit()

    creator = await db.get(User, project.creator_id)
    if creator:
        queue_email(
            to=creator.email,
            subject=f"Новая заявка в проект «{project.title}»",
            body=(
                f"Пользователь {applicant.username} подал заявку на участие в "
                f"проекте «{project.title}». Откройте платформу, чтобы принять "
                "решение и пообщаться в чате."
            ),
        )
    queue_email(
        to=applicant.email,
        subject="Ваша заявка отправлена",
        body=(
            f"Ваша заявка на участие в проекте «{project.title}» отправлена автору. "
            "Создан чат с автором проекта — следите за ответом."
        ),
    )

    await db.refresh(application)
    return application


def _can_decide(user: User, project: Project) -> bool:
    if project.creator_id == user.id:
        return True
    return bool(
        {PlatformRoleName.moderator, PlatformRoleName.developer} & user.role_names
    )


async def accept_application(
    db: AsyncSession, user: User, application_id: int
) -> Application:
    application = await db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    project = await db.get(Project, application.project_id)
    if not _can_decide(user, project):
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    if application.status != ApplicationStatus.pending:
        raise HTTPException(status_code=400, detail="Заявка уже обработана")

    application.status = ApplicationStatus.accepted
    db.add(
        ProjectParticipant(
            project_id=project.id,
            user_id=application.applicant_id,
            role_name=application.role_name,
            is_author=False,
        )
    )
    if application.role_name:
        slot = await db.scalar(
            select(ProjectRoleSlot).where(
                ProjectRoleSlot.project_id == project.id,
                ProjectRoleSlot.role_name == application.role_name,
            )
        )
        if slot:
            slot.filled_count = min(slot.filled_count + 1, slot.needed_count)

    conversation = await db.scalar(
        select(Conversation).where(Conversation.application_id == application.id)
    )
    if conversation:
        db.add(
            Message(
                conversation_id=conversation.id,
                sender_id=None,
                message_type=MessageType.system,
                body="Заявка принята! Добро пожаловать в команду.",
            )
        )

    await notify(
        db,
        application.applicant_id,
        NotificationType.application_accepted,
        title="Заявка принята",
        body=f"Вас приняли в проект «{project.title}».",
        link=f"/projects/{project.id}",
    )
    applicant = await db.get(User, application.applicant_id)
    await db.flush()
    if applicant:
        await check_user_awards(db, applicant)
    await db.commit()

    if applicant:
        queue_email(
            to=applicant.email,
            subject=f"Вас приняли в проект «{project.title}»",
            body=f"Поздравляем! Ваша заявка в проект «{project.title}» принята.",
        )
    await db.refresh(application)
    return application


async def reject_application(
    db: AsyncSession, user: User, application_id: int
) -> Application:
    application = await db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    project = await db.get(Project, application.project_id)
    if not _can_decide(user, project):
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    if application.status != ApplicationStatus.pending:
        raise HTTPException(status_code=400, detail="Заявка уже обработана")

    application.status = ApplicationStatus.rejected
    applicant = await db.get(User, application.applicant_id)
    if applicant:
        await adjust_stars(
            db,
            applicant,
            settings.cost_join_project,
            StarTxnReason.refund,
            note="Возврат за отклонённую заявку",
        )

    conversation = await db.scalar(
        select(Conversation).where(Conversation.application_id == application.id)
    )
    if conversation:
        db.add(
            Message(
                conversation_id=conversation.id,
                sender_id=None,
                message_type=MessageType.system,
                body="К сожалению, заявка отклонена. Звезда возвращена на баланс.",
            )
        )

    await notify(
        db,
        application.applicant_id,
        NotificationType.application_rejected,
        title="Заявка отклонена",
        body=f"Заявка в проект «{project.title}» отклонена.",
        link=f"/projects/{project.id}",
    )
    await db.commit()

    if applicant:
        queue_email(
            to=applicant.email,
            subject=f"Заявка в проект «{project.title}» отклонена",
            body=(
                f"Ваша заявка в проект «{project.title}» была отклонена. "
                "Звезда за участие возвращена на ваш баланс."
            ),
        )
    await db.refresh(application)
    return application
