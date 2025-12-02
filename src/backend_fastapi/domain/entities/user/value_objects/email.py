from dataclasses import dataclass

from email_validator import (
    EmailNotValidError as ValidatorEmailNotValidError,
    validate_email,
)


class EmailNotValidError(ValueError): ...


@dataclass(frozen=True, slots=True)
class UserEmail:
    value: str

    def __post_init__(self) -> None:
        try:
            validated = validate_email(self.value, check_deliverability=False)

        except ValidatorEmailNotValidError as e:
            msg = f"Email is not valid: {e}"
            raise EmailNotValidError(msg) from e

        object.__setattr__(self, "value", validated.normalized)
