from collections.abc import Callable, Coroutine
from typing import Any

from fastapi import FastAPI, Request, status
from starlette.responses import JSONResponse

from backend_fastapi.application.auth.exceptions.general import UserAlreadyExistsError
from backend_fastapi.domain.entities.user.entity import (
    UserPasswordTooLongError,
    UserPasswordTooShortError,
)
from backend_fastapi.domain.entities.user.value_objects.email import EmailNotValidError
from backend_fastapi.domain.entities.user.value_objects.name import UserNameTooLongError


def exception_handler_factory(
    status_code: int, msg: str | None = None
) -> Callable[[Request, Exception], Coroutine[Any, Any, JSONResponse]]:
    async def handler(
        request: Request,  # noqa: ARG001
        exc: Exception,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status_code, content={"message": msg or str(exc)}
        )

    return handler


def setup_exception_handlers(app: FastAPI) -> None:
    app.exception_handlers |= {
        UserAlreadyExistsError: exception_handler_factory(status.HTTP_409_CONFLICT),
        UserNameTooLongError: exception_handler_factory(
            status.HTTP_422_UNPROCESSABLE_CONTENT
        ),
        EmailNotValidError: exception_handler_factory(
            status.HTTP_422_UNPROCESSABLE_CONTENT
        ),
        UserPasswordTooShortError: exception_handler_factory(
            status.HTTP_422_UNPROCESSABLE_CONTENT
        ),
        UserPasswordTooLongError: exception_handler_factory(
            status.HTTP_422_UNPROCESSABLE_CONTENT
        ),
    }
