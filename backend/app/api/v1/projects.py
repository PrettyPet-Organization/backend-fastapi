import math

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.core.deps import CurrentUser, DbSession
from app.models.enums import (
    DevFormat,
    PlatformRoleName,
    ProjectStatus,
    ProjectType,
)
from app.models.project import Project, ProjectRoleSlot
from app.schemas.common import Page
from app.schemas.project import (
    ProjectCreate,
    ProjectDetail,
    ProjectShort,
    ProjectUpdate,
)
from app.services.project_service import create_project as create_project_service

router = APIRouter(prefix="/projects", tags=["projects"])

_DETAIL_OPTIONS = (
    selectinload(Project.creator),
    selectinload(Project.role_slots),
    selectinload(Project.participants),
)


async def _get_detail(db: DbSession, project_id: int) -> Project:
    result = await db.execute(
        select(Project).where(Project.id == project_id).options(*_DETAIL_OPTIONS)
    )
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")
    return project


@router.get("", response_model=Page[ProjectShort])
async def list_projects(
    db: DbSession,
    search: str | None = Query(default=None),
    project_type: ProjectType | None = None,
    status_filter: ProjectStatus | None = Query(default=None, alias="status"),
    dev_format: DevFormat | None = None,
    role_name: str | None = None,
    min_participants: int | None = Query(default=None, ge=2, le=10),
    max_participants: int | None = Query(default=None, ge=2, le=10),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=12, ge=1, le=100),
) -> Page[ProjectShort]:
    stmt = select(Project).options(
        selectinload(Project.role_slots), selectinload(Project.participants)
    )
    if search:
        like = f"%{search}%"
        stmt = stmt.where(
            or_(Project.title.ilike(like), Project.description.ilike(like))
        )
    if project_type:
        stmt = stmt.where(Project.project_type == project_type)
    if status_filter:
        stmt = stmt.where(Project.status == status_filter)
    if dev_format:
        stmt = stmt.where(Project.dev_format == dev_format)
    if min_participants:
        stmt = stmt.where(Project.participants_max >= min_participants)
    if max_participants:
        stmt = stmt.where(Project.participants_min <= max_participants)
    if role_name:
        stmt = stmt.where(
            Project.role_slots.any(ProjectRoleSlot.role_name.ilike(f"%{role_name}%"))
        )

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = stmt.order_by(Project.created_at.desc()).offset((page - 1) * size).limit(size)
    rows = (await db.execute(stmt)).scalars().unique().all()

    items = [ProjectShort.model_validate(p) for p in rows]
    return Page(
        items=items,
        total=total,
        page=page,
        size=size,
        pages=max(math.ceil(total / size), 1),
    )


@router.post("", response_model=ProjectDetail, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate, current: CurrentUser, db: DbSession
) -> ProjectDetail:
    project = await create_project_service(db, current, payload)
    detail = await _get_detail(db, project.id)
    return ProjectDetail.model_validate(detail)


@router.get("/mine/list", response_model=list[ProjectShort])
async def my_projects(current: CurrentUser, db: DbSession) -> list[ProjectShort]:
    from app.models.project import ProjectParticipant

    stmt = (
        select(Project)
        .where(
            or_(
                Project.creator_id == current.id,
                Project.participants.any(ProjectParticipant.user_id == current.id),
            )
        )
        .options(
            selectinload(Project.role_slots), selectinload(Project.participants)
        )
        .order_by(Project.created_at.desc())
    )
    rows = (await db.execute(stmt)).scalars().unique().all()
    return [ProjectShort.model_validate(p) for p in rows]


@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(project_id: int, db: DbSession) -> ProjectDetail:
    project = await _get_detail(db, project_id)
    return ProjectDetail.model_validate(project)


def _can_manage(user, project) -> bool:
    if project.creator_id == user.id:
        return True
    return bool(
        {PlatformRoleName.moderator, PlatformRoleName.developer} & user.role_names
    )


@router.patch("/{project_id}", response_model=ProjectDetail)
async def update_project(
    project_id: int, payload: ProjectUpdate, current: CurrentUser, db: DbSession
) -> ProjectDetail:
    project = await _get_detail(db, project_id)
    if not _can_manage(current, project):
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    await db.commit()
    project = await _get_detail(db, project_id)
    return ProjectDetail.model_validate(project)


@router.post("/{project_id}/status/{new_status}", response_model=ProjectDetail)
async def change_status(
    project_id: int,
    new_status: ProjectStatus,
    current: CurrentUser,
    db: DbSession,
) -> ProjectDetail:
    project = await _get_detail(db, project_id)
    if not _can_manage(current, project):
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    project.status = new_status
    await db.commit()

    if new_status == ProjectStatus.finished:
        from app.models.user import User
        from app.services.mailer import queue_email

        for participant in project.participants:
            user = await db.get(User, participant.user_id)
            if user:
                queue_email(
                    to=user.email,
                    subject=f"Проект «{project.title}» завершён",
                    body=(
                        f"Проект «{project.title}», в котором вы участвовали, "
                        "был завершён. Спасибо за участие!"
                    ),
                )

    project = await _get_detail(db, project_id)
    return ProjectDetail.model_validate(project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int, current: CurrentUser, db: DbSession
) -> None:
    project = await _get_detail(db, project_id)
    if not _can_manage(current, project):
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    await db.delete(project)
    await db.commit()
