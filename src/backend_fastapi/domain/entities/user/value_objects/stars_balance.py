from dataclasses import dataclass


class NegativeUserBalanceError(ValueError): ...


@dataclass(frozen=True, slots=True)
class UserStarsBalance:
    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            msg = "User balance stars cannot be negative."
            raise NegativeUserBalanceError(msg)
