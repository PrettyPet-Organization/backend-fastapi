import datetime as dt

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Response

from backend_fastapi.adapters.http.schema.base import BaseSchemaCamelCase
from backend_fastapi.adapters.http.v1.user.auth.jwt.service import JWTService
from backend_fastapi.adapters.http.v1.user.schema import (
    UserEmailField,
    UserPasswordField,
)
from backend_fastapi.application.auth.user_login_uc import UserLoginUseCase
from backend_fastapi.domain.entities.user.types_.id_ import UserID


router = APIRouter(route_class=DishkaRoute)


class UserLoginInputSchema(BaseSchemaCamelCase):
    email: UserEmailField
    password: UserPasswordField


class UserLoginOutputSchema(BaseSchemaCamelCase):
    user_id: UserID


@router.post("/")
async def login(
    login_data: UserLoginInputSchema,
    login_usecase: FromDishka[UserLoginUseCase],
    jwt_service: FromDishka[JWTService],
    response: Response,
) -> UserLoginOutputSchema:
    user_id = await login_usecase.execute(login_data)
    encoded_jwt = jwt_service.generate_token(user_id, dt.datetime.now(dt.UTC))
    jwt_service.set_jwt_cookie(encoded_jwt, response)
    return UserLoginOutputSchema(user_id=user_id)
