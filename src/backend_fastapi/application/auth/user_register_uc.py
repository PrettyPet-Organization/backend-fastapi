import datetime as dt
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field
from typing import Final, Protocol

from backend_fastapi.application.auth.exceptions.general import UserAlreadyExistsError
from backend_fastapi.application.ports.dao.skill_dao import SkillDAO
from backend_fastapi.application.ports.dao.user_dao import UserDAO
from backend_fastapi.application.ports.repositories.user_repository import (
    UserRepository,
)
from backend_fastapi.application.ports.transaction_manager import TransactionManager
from backend_fastapi.domain.entities.common.value_objects import URL
from backend_fastapi.domain.entities.skill.types_.id_ import SkillID
from backend_fastapi.domain.entities.user.entity import DomainUser
from backend_fastapi.domain.entities.user.types_.id_ import UserID
from backend_fastapi.domain.entities.user.utils.id_generator import generate_user_id
from backend_fastapi.domain.entities.user.value_objects.bio import UserBio
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail
from backend_fastapi.domain.entities.user.value_objects.link import UserLinkName
from backend_fastapi.domain.entities.user.value_objects.name import UserName
from backend_fastapi.domain.entities.user.value_objects.stars_balance import (
    UserStarsBalance,
)


USER_STARS_BALANCE_INITIAL_BONUS = 3


class LinkInputDTO(Protocol):
    name: Final[str]
    url: Final[str]


class UserRegisterInputDTO(Protocol):
    email: Final[str]
    password: Final[str]
    name: Final[str]
    main_stack: Final[AbstractSet[SkillID]]
    links: Final[AbstractSet[LinkInputDTO]]

    photo_url: Final[str | None]
    birth_date: Final[dt.date | None]
    bio: Final[str | None]
    city: Final[str | None]


@dataclass(frozen=True, slots=True)
class LinkRegisterOutputDTO:
    name: str
    url: str


@dataclass(frozen=True, slots=True)
class UserRegisterOutputDTO:
    user_id: UserID
    email: str
    name: str
    stars_balance: int
    created_at: dt.datetime
    updated_at: dt.datetime
    skills: AbstractSet[SkillID]
    links: AbstractSet[LinkRegisterOutputDTO]

    photo_url: str | None
    birth_date: dt.date | None
    bio: str | None
    city: str | None

    is_active: bool = field(default=True, kw_only=True)


class SkillDoesNotExistError(Exception): ...


class UserRegisterUseCase:
    def __init__(
        self,
        user_repo: UserRepository,
        user_dao: UserDAO,
        skill_dao: SkillDAO,
        transaction_manager: TransactionManager,
    ) -> None:
        self._user_repo = user_repo
        self._user_dao = user_dao
        self._skill_dao = skill_dao
        self._transaction_manager = transaction_manager

    async def execute(
        self, register_dto: UserRegisterInputDTO
    ) -> UserRegisterOutputDTO:
        email_vo = UserEmail(register_dto.email)
        if await self._user_dao.exists_with_email(email_vo):
            msg = f"User with email {email_vo.value} already exists."
            raise UserAlreadyExistsError(msg)
        
        non_existent_skill_ids = await self._skill_dao.exclude_existent_ids(
            register_dto.main_stack
        )
        if len(non_existent_skill_ids) > 0:
            msg = f"Some skills do not exist: {non_existent_skill_ids}."
            raise SkillDoesNotExistError(msg)

        user_id = generate_user_id()
        now = dt.datetime.now(dt.UTC)
        new_user = DomainUser(
            id_=user_id,
            email=email_vo,
            raw_password=register_dto.password,
            name=UserName(register_dto.name),
            stars_balance=UserStarsBalance(USER_STARS_BALANCE_INITIAL_BONUS),
            created_at=now,
            updated_at=now,
            skills=dict.fromkeys(register_dto.main_stack, True),
            photo_url=URL(register_dto.photo_url) if register_dto.photo_url else None,
            birth_date=register_dto.birth_date,
            bio=UserBio(register_dto.bio) if register_dto.bio else None,
            city=register_dto.city,
            links={
                URL(link.url): UserLinkName(link.name) for link in register_dto.links
            },
        )

        self._user_repo.add(new_user)
        await self._transaction_manager.commit()

        return UserRegisterOutputDTO(
            user_id=new_user.id_,
            email=new_user.email.value,
            name=new_user.name.value,
            stars_balance=new_user.stars_balance.value,
            created_at=new_user.created_at,
            updated_at=new_user.updated_at,
            skills=new_user.get_skills().keys(),
            links={
                LinkRegisterOutputDTO(name=name.value, url=url.value)
                for url, name in new_user.get_links().items()
            },
            photo_url=new_user.photo_url.value if new_user.photo_url else None,
            birth_date=new_user.get_birth_date(),
            bio=new_user.bio.value if new_user.bio else None,
            city=new_user.city,
            is_active=new_user.is_active,
        )
