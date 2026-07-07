from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.deps import CurrentUser, DbSession
from app.models.application import Application, Conversation
from app.models.enums import PlatformRoleName
from app.models.project import Project
from app.schemas.application import ApplicationCreate, ApplicationOut
from app.services.application_service import (
    accept_application,
    apply_to_project,
    reject_application,
)

router = APIRouter(tags=["applications"])


async def _serialize(db: DbSession, application: Application) -> ApplicationOut:
    conv_id = await db.scalar(
        select(Conversation.id).where(Conversation.application_id == application.id)
    )
    out = ApplicationOut.model_validate(application)
    out.conversation_id = conv_id
    return out


@router.post("/projects/{project_id}/apply", response_model=ApplicationOut)
async def apply(
    project_id: int,
    payload: ApplicationCreate,
    current: CurrentUser,
    db: DbSession,
) -> ApplicationOut:
    application = await apply_to_project(db, current, project_id, payload)
    result = await db.execute(
        select(Application)
        .where(Application.id == application.id)
        .options(selectinload(Application.applicant))
    )
    application = result.scalar_one()
    return await _serialize(db, application)


@router.get(
    "/projects/{project_id}/applications", response_model=list[ApplicationOut]
)
async def list_project_applications(
    project_id: int, current: CurrentUser, db: DbSession
) -> list[ApplicationOut]:
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")
    is_admin = bool(
        {PlatformRoleName.moderator, PlatformRoleName.developer} & current.role_names
    )
    if project.creator_id != current.id and not is_admin:
        raise HTTPException(status_code=403, detail="Недостаточно прав")

    result = await db.execute(
        select(Application)
        .where(Application.project_id == project_id)
        .options(selectinload(Application.applicant))
        .order_by(Application.created_at.desc())
    )
    apps = result.scalars().all()
    return [await _serialize(db, a) for a in apps]


@router.get("/applications/mine", response_model=list[ApplicationOut])
async def my_applications(
    current: CurrentUser, db: DbSession
) -> list[ApplicationOut]:
    result = await db.execute(
        select(Application)
        .where(Application.applicant_id == current.id)
        .options(selectinload(Application.applicant))
        .order_by(Application.created_at.desc())
    )
    apps = result.scalars().all()
    return [await _serialize(db, a) for a in apps]


@router.post("/applications/{application_id}/accept", response_model=ApplicationOut)
async def accept(
    application_id: int, current: CurrentUser, db: DbSession
) -> ApplicationOut:
    application = await accept_application(db, current, application_id)
    result = await db.execute(
        select(Application)
        .where(Application.id == application.id)
        .options(selectinload(Application.applicant))
    )
    return await _serialize(db, result.scalar_one())


@router.post("/applications/{application_id}/reject", response_model=ApplicationOut)
async def reject(
    application_id: int, current: CurrentUser, db: DbSession
) -> ApplicationOut:
    application = await reject_application(db, current, application_id)
    result = await db.execute(
        select(Application)
        .where(Application.id == application.id)
        .options(selectinload(Application.applicant))
    )
    return await _serialize(db, result.scalar_one())
