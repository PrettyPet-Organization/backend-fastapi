from dataclasses import dataclass


USER_LINK_NAME_MIN_LENGTH = 1
USER_LINK_NAME_MAX_LENGTH = 64


class UserLinkNameTooShortError(ValueError): ...


class UserLinkNameTooLongError(ValueError): ...


@dataclass(frozen=True, slots=True)
class UserLinkName:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) < USER_LINK_NAME_MIN_LENGTH:
            msg = (
                "User link name too short. "
                f"Minimum length is {USER_LINK_NAME_MIN_LENGTH} characters."
            )
            raise UserLinkNameTooShortError(msg)
        if len(self.value) > USER_LINK_NAME_MAX_LENGTH:
            msg = (
                "User link name too long. "
                f"Maximum length is {USER_LINK_NAME_MAX_LENGTH} characters."
            )
            raise UserLinkNameTooLongError(msg)
