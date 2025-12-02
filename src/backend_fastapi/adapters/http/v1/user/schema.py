import datetime as dt
from typing import Annotated

from pydantic import ConfigDict, Field

from backend_fastapi.adapters.http.schema.base import BaseSchemaCamelCase
from backend_fastapi.domain.entities.skill.types_.id_ import SkillID
from backend_fastapi.domain.entities.user.entity import (
    USER_LINKS_MAX_COUNT,
    USER_MIN_AGE_YEARS,
    USER_PASSWORD_MAX_LENGTH,
    USER_PASSWORD_MIN_LENGTH,
    USER_PRIMARY_SKILLS_MAX_QUANTITY,
    USER_SKILLS_MIN_LENGTH,
)
from backend_fastapi.domain.entities.user.value_objects.bio import (
    USER_BIO_MAX_LENGTH,
    USER_BIO_MIN_LENGTH,
)
from backend_fastapi.domain.entities.user.value_objects.link import (
    USER_LINK_NAME_MAX_LENGTH,
    USER_LINK_NAME_MIN_LENGTH,
)
from backend_fastapi.domain.entities.user.value_objects.name import (
    USER_NAME_MAX_LENGTH,
    USER_NAME_MIN_LENGTH,
)


type UserLinkNameField = Annotated[
    str,
    Field(
        json_schema_extra={
            "minLength": USER_LINK_NAME_MIN_LENGTH,
            "maxLength": USER_LINK_NAME_MAX_LENGTH,
        }
    ),
]

type UserLinkURLField = Annotated[str, Field(json_schema_extra={"format": "uri"})]


class UserLinkSchema(BaseSchemaCamelCase):
    name: UserLinkNameField
    url: UserLinkURLField

    model_config = ConfigDict(frozen=True)


type UserNameField = Annotated[
    str,
    Field(
        json_schema_extra={
            "minLength": USER_NAME_MIN_LENGTH,
            "maxLength": USER_NAME_MAX_LENGTH,
        }
    ),
]
type UserEmailField = Annotated[str, Field(json_schema_extra={"format": "email"})]

type UserMainStackField = Annotated[
    set[SkillID],
    Field(
        json_schema_extra={
            "minItems": USER_SKILLS_MIN_LENGTH,
            "maxItems": USER_PRIMARY_SKILLS_MAX_QUANTITY,
        }
    ),
]

type UserLinksField = Annotated[
    set[UserLinkSchema], Field(json_schema_extra={"maxItems": USER_LINKS_MAX_COUNT})
]

type UserPhotoURLField = Annotated[str, Field(json_schema_extra={"format": "uri"})]

type UserBioField = Annotated[
    str,
    Field(
        json_schema_extra={
            "minLength": USER_BIO_MIN_LENGTH,
            "maxLength": USER_BIO_MAX_LENGTH,
        }
    ),
]

type UserStarsBalanceField = Annotated[int, Field(json_schema_extra={"minimum": 0})]

type UserPasswordField = Annotated[
    str,
    Field(
        json_schema_extra={
            "minLength": USER_PASSWORD_MIN_LENGTH,
            "maxLength": USER_PASSWORD_MAX_LENGTH,
        }
    ),
]


type UserBirthDateField = Annotated[
    dt.date,
    Field(
        description=(
            f"User's birth date. User must be at least {USER_MIN_AGE_YEARS} years old."
        )
    ),
]
