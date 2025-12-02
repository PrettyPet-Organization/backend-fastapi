from dataclasses import dataclass

import validators


class InvalidURLError(ValueError): ...


@dataclass(frozen=True, slots=True)
class URL:
    value: str

    def __post_init__(self) -> None:
        if not validators.url(self.value):
            msg = "Invalid URL format."
            raise InvalidURLError(msg)
