from typing import Final, Protocol

from backend_fastapi.application.auth.exceptions.general import (
    InvalidUserPasswordError,
    UserDoesNotExistError,
)
from backend_fastapi.application.ports.dao.user_dao import UserDAO
from backend_fastapi.domain.entities.user.types_.id_ import UserID
from backend_fastapi.domain.entities.user.utils.password import verify_user_password
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail


class UserLoginInputDTO(Protocol):
    email: Final[str]
    password: Final[str]


class UserLoginUseCase:
    def __init__(self, user_dao: UserDAO) -> None:
        self._user_dao = user_dao

    async def execute(self, login_dto: UserLoginInputDTO) -> UserID:
        email_vo = UserEmail(login_dto.email)
        result = await self._user_dao.get_id_and_password_by_email(email_vo)
        if result is None:
            msg = f"User with email {email_vo.value} does not exist."
            raise UserDoesNotExistError(msg)

        user_id, password_hash = result
        if verify_user_password(login_dto.password, password_hash) is False:
            msg = "Invalid password provided."
            raise InvalidUserPasswordError(msg)
        return user_id
