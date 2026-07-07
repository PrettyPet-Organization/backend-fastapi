import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import exists, select

from app.core.config import settings
from app.core.deps import DbSession
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.enums import AccountType, PlatformRoleName, StarTxnReason
from app.models.user import PlatformRole, User, UserPlatformRole
from app.schemas.auth import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.services.awards import grant_award
from app.services.mailer import queue_email
from app.services.monetization import adjust_stars
from app.services.user_service import generate_username

router = APIRouter(prefix="/auth", tags=["auth"])


async def _assign_role(db, user: User, role_name: PlatformRoleName) -> None:
    role = await db.scalar(
        select(PlatformRole).where(PlatformRole.name == role_name)
    )
    if role is None:
        role = PlatformRole(name=role_name)
        db.add(role)
        await db.flush()
    db.add(UserPlatformRole(user_id=user.id, role_id=role.id))


@router.post(
    "/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED
)
async def register(payload: RegisterRequest, db: DbSession) -> TokenResponse:
    email_taken = await db.scalar(
        select(exists().where(User.email == payload.email))
    )
    if email_taken:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Пользователь с такой почтой уже существует",
        )

    username = payload.username
    if not username:
        username = await generate_username(db)
    else:
        taken = await db.scalar(select(exists().where(User.username == username)))
        if taken:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Это имя пользователя уже занято",
            )

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        username=username,
        account_type=payload.account_type,
        is_hidden=payload.is_hidden if payload.account_type == AccountType.legal else False,
        balance_stars=0,
    )
    db.add(user)
    await db.flush()

    await _assign_role(db, user, PlatformRoleName.user)
    if payload.account_type == AccountType.legal:
        await _assign_role(db, user, PlatformRoleName.legal)

    await adjust_stars(
        db,
        user,
        settings.signup_bonus_stars,
        StarTxnReason.signup_bonus,
        note="Бонус за регистрацию",
    )
    await grant_award(db, user, "welcome")

    await db.commit()

    queue_email(
        to=user.email,
        subject="Добро пожаловать в PrettyPet!",
        body=(
            f"Здравствуйте, {user.username}!\n\n"
            "Вы успешно зарегистрировались на платформе PrettyPet. "
            f"Вам начислено {settings.signup_bonus_stars} звезды для старта. "
            "Заполните профиль, чтобы получать больше возможностей и наград."
        ),
    )

    subject = str(user.id)
    return TokenResponse(
        access_token=create_access_token(subject),
        refresh_token=create_refresh_token(subject),
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    user = await db.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверная почта или пароль",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Аккаунт заблокирован",
        )
    subject = str(user.id)
    return TokenResponse(
        access_token=create_access_token(subject),
        refresh_token=create_refresh_token(subject),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: DbSession) -> TokenResponse:
    data = decode_token(payload.refresh_token)
    if data is None or data.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Недействительный refresh-токен",
        )
    subject = data["sub"]
    try:
        user = await db.get(User, uuid.UUID(subject))
    except ValueError:
        user = None
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Пользователь не найден"
        )
    return TokenResponse(
        access_token=create_access_token(subject),
        refresh_token=create_refresh_token(subject),
    )
