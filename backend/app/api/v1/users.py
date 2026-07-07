import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from sqlalchemy import delete, exists, select

from app.core.deps import CurrentUser, DbSession
from app.models.user import Skill, User, UserSkill
from app.schemas.misc import UploadResponse
from app.schemas.user import (
    ProfileCompletion,
    ProfileStep2,
    SkillAssign,
    SkillOut,
    UserProfile,
    UserPublic,
    UserUpdate,
)
from app.services.awards import check_user_awards
from app.services.storage import upload_file
from app.services.user_service import (
    load_full_user,
    profile_completion_info,
    serialize_profile,
)

router = APIRouter(tags=["users"])

MAX_AVATAR_BYTES = 5 * 1024 * 1024
MAX_CV_BYTES = 10 * 1024 * 1024
ALLOWED_IMAGE = {"image/png", "image/jpeg", "image/webp", "image/gif"}
ALLOWED_CV = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


async def _refreshed_profile(db: DbSession, user_id: uuid.UUID) -> UserProfile:
    user = await load_full_user(db, user_id)
    return serialize_profile(user)


@router.get("/users/me", response_model=UserProfile)
async def get_me(current: CurrentUser, db: DbSession) -> UserProfile:
    return await _refreshed_profile(db, current.id)


@router.get("/users/me/completion", response_model=ProfileCompletion)
async def get_completion(current: CurrentUser, db: DbSession) -> ProfileCompletion:
    user = await load_full_user(db, current.id)
    return profile_completion_info(user)


@router.patch("/users/me", response_model=UserProfile)
async def update_me(
    payload: UserUpdate, current: CurrentUser, db: DbSession
) -> UserProfile:
    user = await load_full_user(db, current.id)
    data = payload.model_dump(exclude_unset=True)

    if "username" in data and data["username"]:
        taken = await db.scalar(
            select(exists().where(User.username == data["username"], User.id != user.id))
        )
        if taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Это имя пользователя уже занято",
            )
    for key, value in data.items():
        setattr(user, key, value)

    await db.flush()
    await check_user_awards(db, user)
    await db.commit()
    return await _refreshed_profile(db, current.id)


@router.put("/users/me/step2", response_model=UserProfile)
async def registration_step2(
    payload: ProfileStep2, current: CurrentUser, db: DbSession
) -> UserProfile:
    """Second registration step: personal/professional info (skippable)."""
    user = await load_full_user(db, current.id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    await db.flush()
    await check_user_awards(db, user)
    await db.commit()
    return await _refreshed_profile(db, current.id)


@router.post("/users/me/avatar", response_model=UserProfile)
async def upload_avatar(
    current: CurrentUser, db: DbSession, file: UploadFile = File(...)
) -> UserProfile:
    content = await file.read()
    if file.content_type not in ALLOWED_IMAGE:
        raise HTTPException(status_code=400, detail="Недопустимый формат изображения")
    if len(content) > MAX_AVATAR_BYTES:
        raise HTTPException(status_code=400, detail="Файл слишком большой (макс. 5MB)")
    url = upload_file(
        data=content,
        content_type=file.content_type,
        prefix="avatars",
        filename=file.filename or "avatar.png",
    )
    user = await load_full_user(db, current.id)
    user.avatar_url = url
    await db.flush()
    await check_user_awards(db, user)
    await db.commit()
    return await _refreshed_profile(db, current.id)


@router.post("/users/me/cv", response_model=UserProfile)
async def upload_cv(
    current: CurrentUser, db: DbSession, file: UploadFile = File(...)
) -> UserProfile:
    content = await file.read()
    if file.content_type not in ALLOWED_CV:
        raise HTTPException(status_code=400, detail="Допустимы PDF или DOC/DOCX")
    if len(content) > MAX_CV_BYTES:
        raise HTTPException(status_code=400, detail="Файл слишком большой (макс. 10MB)")
    url = upload_file(
        data=content,
        content_type=file.content_type,
        prefix="cv",
        filename=file.filename or "cv.pdf",
    )
    user = await load_full_user(db, current.id)
    user.cv_url = url
    await db.flush()
    await check_user_awards(db, user)
    await db.commit()
    return await _refreshed_profile(db, current.id)


@router.post("/uploads/file", response_model=UploadResponse)
async def upload_generic(
    current: CurrentUser, file: UploadFile = File(...)
) -> UploadResponse:
    content = await file.read()
    if len(content) > MAX_CV_BYTES:
        raise HTTPException(status_code=400, detail="Файл слишком большой (макс. 10MB)")
    url = upload_file(
        data=content,
        content_type=file.content_type or "application/octet-stream",
        prefix="uploads",
        filename=file.filename or "file.bin",
    )
    return UploadResponse(url=url)


# ---- Skills ----


@router.get("/skills", response_model=list[SkillOut])
async def list_skills(db: DbSession) -> list[Skill]:
    result = await db.execute(select(Skill).order_by(Skill.name))
    return list(result.scalars().all())


@router.post("/users/me/skills", response_model=UserProfile)
async def add_skill(
    payload: SkillAssign, current: CurrentUser, db: DbSession
) -> UserProfile:
    skill = await db.get(Skill, payload.skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Навык не найден")
    existing = await db.get(UserSkill, (current.id, payload.skill_id))
    if existing:
        existing.level = payload.level
    else:
        db.add(
            UserSkill(
                user_id=current.id, skill_id=payload.skill_id, level=payload.level
            )
        )
    await db.flush()
    user = await load_full_user(db, current.id)
    await check_user_awards(db, user)
    await db.commit()
    return await _refreshed_profile(db, current.id)


@router.delete("/users/me/skills/{skill_id}", response_model=UserProfile)
async def remove_skill(
    skill_id: int, current: CurrentUser, db: DbSession
) -> UserProfile:
    await db.execute(
        delete(UserSkill).where(
            UserSkill.user_id == current.id, UserSkill.skill_id == skill_id
        )
    )
    await db.commit()
    return await _refreshed_profile(db, current.id)


@router.get("/users/{user_id}", response_model=UserPublic)
async def get_user(user_id: uuid.UUID, db: DbSession) -> User:
    user = await db.get(User, user_id)
    if user is None or not user.is_active or user.is_hidden:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user
