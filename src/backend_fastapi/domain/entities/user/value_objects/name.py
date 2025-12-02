from dataclasses import dataclass


USER_NAME_MIN_LENGTH = 3
USER_NAME_MAX_LENGTH = 50


class UserNameTooShortError(ValueError): ...


class UserNameTooLongError(ValueError): ...


@dataclass(frozen=True, slots=True)
class UserName:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) < USER_NAME_MIN_LENGTH:
            msg = (
                "User name too short. "
                f"Minimum length is {USER_NAME_MIN_LENGTH} characters."
            )
            raise UserNameTooShortError(msg)
        if len(self.value) > USER_NAME_MAX_LENGTH:
            msg = (
                "User name too long. "
                f"Maximum length is {USER_NAME_MAX_LENGTH} characters."
            )
            raise UserNameTooLongError(msg)
