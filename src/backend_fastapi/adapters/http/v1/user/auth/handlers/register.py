import datetime as dt
from typing import Annotated, Literal

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Response, status
from pydantic import Field

from backend_fastapi.adapters.http.schema.base import BaseSchemaCamelCase
from backend_fastapi.adapters.http.v1.user.auth.jwt.service import JWTService
from backend_fastapi.adapters.http.v1.user.schema import (
    UserBioField,
    UserBirthDateField,
    UserEmailField,
    UserLinksField,
    UserMainStackField,
    UserNameField,
    UserPasswordField,
    UserPhotoURLField,
)
from backend_fastapi.application.auth.user_register_uc import (
    USER_STARS_BALANCE_INITIAL_BONUS,
    UserRegisterOutputDTO,
    UserRegisterUseCase,
)
from backend_fastapi.domain.entities.user.types_.id_ import UserID


router = APIRouter(route_class=DishkaRoute)


class UserRegisterInputSchema(BaseSchemaCamelCase):
    email: UserEmailField
    password: UserPasswordField
    name: UserNameField
    main_stack: UserMainStackField
    links: UserLinksField
    photo_url: UserPhotoURLField | None
    birth_date: UserBirthDateField | None
    bio: UserBioField | None
    city: str | None


class UserRegisterOutputSchema(BaseSchemaCamelCase):
    user_id: UserID
    email: UserEmailField
    name: UserNameField
    stars_balance: Annotated[
        int, Field(json_schema_extra={"const": USER_STARS_BALANCE_INITIAL_BONUS})
    ]
    created_at: dt.datetime
    updated_at: dt.datetime
    skills: UserMainStackField
    links: UserLinksField
    photo_url: UserPhotoURLField | None
    birth_date: UserBirthDateField | None
    bio: UserBioField | None
    city: str | None
    is_active: Literal[True]


@router.post(
    "/", status_code=status.HTTP_201_CREATED, response_model=UserRegisterOutputSchema
)
async def register(
    register_data: UserRegisterInputSchema,
    register_usecase: FromDishka[UserRegisterUseCase],
    jwt_service: FromDishka[JWTService],
    response: Response,
) -> UserRegisterOutputDTO:
    usecase_output_dto = await register_usecase.execute(register_data)
    encoded_jwt = jwt_service.generate_token(
        usecase_output_dto.user_id, usecase_output_dto.created_at
    )
    jwt_service.set_jwt_cookie(encoded_jwt, response)
    return usecase_output_dto
