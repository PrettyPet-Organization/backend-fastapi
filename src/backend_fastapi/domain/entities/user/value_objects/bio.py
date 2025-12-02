from dataclasses import dataclass


USER_BIO_MIN_LENGTH = 1
USER_BIO_MAX_LENGTH = 2048


class UserBioTooShortError(ValueError): ...


class UserBioTooLongError(ValueError): ...


@dataclass(frozen=True, slots=True)
class UserBio:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) < USER_BIO_MIN_LENGTH:
            msg = (
                "User bio too short. "
                f"Minimum length is {USER_BIO_MIN_LENGTH} characters."
            )
            raise UserBioTooShortError(msg)
        if len(self.value) > USER_BIO_MAX_LENGTH:
            msg = (
                "User bio too long. "
                f"Maximum length is {USER_BIO_MAX_LENGTH} characters."
            )
            raise UserBioTooLongError(msg)
