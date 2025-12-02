from dataclasses import dataclass


SKILL_NAME_MIN_LENGTH = 3
SKILL_NAME_MAX_LENGTH = 40


class SkillNameTooShortError(ValueError): ...


class SkillNameTooLongError(ValueError): ...


@dataclass(frozen=True, slots=True)
class SkillName:
    value: str

    def __post_init__(self) -> None:
        if len(self.value) < SKILL_NAME_MIN_LENGTH:
            msg = (
                "Skill name too short. "
                f"Minimum length is {SKILL_NAME_MIN_LENGTH} characters."
            )
            raise SkillNameTooShortError(msg)
        if len(self.value) > SKILL_NAME_MAX_LENGTH:
            msg = (
                "Skill name too long. "
                f"Maximum length is {SKILL_NAME_MIN_LENGTH} characters."
            )
            raise SkillNameTooLongError(msg)
        object.__setattr__(self, "value", self.value.capitalize())
