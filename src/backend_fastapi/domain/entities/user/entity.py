import datetime as dt

from dateutil.relativedelta import relativedelta

from backend_fastapi.domain.entities.common.value_objects import URL
from backend_fastapi.domain.entities.skill.types_.id_ import SkillID
from backend_fastapi.domain.entities.user.types_.id_ import UserID
from backend_fastapi.domain.entities.user.utils.password import hash_user_password
from backend_fastapi.domain.entities.user.value_objects.bio import UserBio
from backend_fastapi.domain.entities.user.value_objects.email import UserEmail
from backend_fastapi.domain.entities.user.value_objects.link import UserLinkName
from backend_fastapi.domain.entities.user.value_objects.name import UserName
from backend_fastapi.domain.entities.user.value_objects.stars_balance import (
    UserStarsBalance,
)


USER_SKILLS_MIN_LENGTH = 1
USER_SKILLS_MAX_LENGTH = 30
USER_PRIMARY_SKILLS_MAX_QUANTITY = 10

USER_LINKS_MAX_COUNT = 10

USER_PASSWORD_MIN_LENGTH = 8
USER_PASSWORD_MAX_LENGTH = 256

USER_MIN_AGE_YEARS = 13


class UserSkillSetTooShortError(ValueError): ...


class UserSkillSetTooLongError(ValueError): ...


class UserPrimarySkillSetTooLongError(ValueError): ...


class UserLinkSetTooLongError(ValueError): ...


class UserPasswordTooShortError(ValueError): ...


class UserPasswordTooLongError(ValueError): ...


class UserAgeTooYoungError(ValueError): ...


class DomainUser:
    """Domain model representing a user in the system."""

    def __init__(
        self,
        id_: UserID,
        email: UserEmail,
        raw_password: str,
        name: UserName,
        stars_balance: UserStarsBalance,
        created_at: dt.datetime,
        updated_at: dt.datetime,
        skills: dict[SkillID, bool],
        links: dict[URL, UserLinkName],
        photo_url: URL | None = None,
        birth_date: dt.date | None = None,
        bio: UserBio | None = None,
        city: str | None = None,
        *,
        is_active: bool = True,
    ) -> None:
        """Domain model representing a user in the system.

        Args:
            id_: Unique identifier of the user.
            email: User's unique email address.
            raw_password: User's raw password.
            name: User's display name.
            stars_balance: User's stars balance.
            created_at: Timestamp of user creation.
            updated_at: Timestamp of the last user update.
            photo_url: URL to the user's photo.
            skills: Mapping of skill IDs to their primary status for the user.
                Must contain between 1 and 30 skills, with maximum 10 primary skills.
            links: Mapping of link URLs to their corresponding UserLinkName.
                Maximum 10 links allowed.
            birth_date: User's birth date. User must be at least 13 years old.
            bio: Short biography of the user.
            city: City where the user resides.
            is_active: Indicates if the user account is active.

        """
        self._skills = skills
        self._primary_skills_quantity = sum(self._skills.values())
        self._validate_skills_min_length()
        self._validate_primary_skills_max_length()
        self._validate_skills_max_length()

        self._links = links
        self._validate_links_max_length()

        self.id_ = id_
        self.email = email

        self._validate_raw_password(raw_password)
        self.password_hash = hash_user_password(raw_password)

        self.name = name
        self.stars_balance = stars_balance
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_active = is_active

        self.photo_url = photo_url

        self._birth_date = birth_date
        self._validate_age_min_value()

        self.bio = bio
        self.city = city

    def _validate_skills_min_length(self) -> None:
        if len(self._skills) < USER_SKILLS_MIN_LENGTH:
            msg = (
                "User skill set too short. "
                f"Minimum size is {USER_SKILLS_MIN_LENGTH} skills."
            )
            raise UserSkillSetTooShortError(msg)

    def _validate_primary_skills_max_length(self) -> None:
        if self._primary_skills_quantity > USER_PRIMARY_SKILLS_MAX_QUANTITY:
            msg = (
                "User primary skill set too long. "
                f"Maximum size is {USER_PRIMARY_SKILLS_MAX_QUANTITY} skills."
            )
            raise UserPrimarySkillSetTooLongError(msg)

    def _validate_skills_max_length(self) -> None:
        if len(self._skills) > USER_SKILLS_MAX_LENGTH:
            msg = (
                "User skill set too long. "
                f"Maximum size is {USER_SKILLS_MAX_LENGTH} skills."
            )
            raise UserSkillSetTooLongError(msg)

    def _validate_links_max_length(self) -> None:
        if len(self._links) > USER_LINKS_MAX_COUNT:
            msg = (
                f"User link set too long. Maximum size is {USER_LINKS_MAX_COUNT} links."
            )
            raise UserLinkSetTooLongError(msg)

    def _validate_raw_password(self, raw_password: str) -> None:
        if len(raw_password) < USER_PASSWORD_MIN_LENGTH:
            msg = (
                "User password too short. "
                f"Minimum length is {USER_PASSWORD_MIN_LENGTH} characters."
            )
            raise UserPasswordTooShortError(msg)
        if len(raw_password) > USER_PASSWORD_MAX_LENGTH:
            msg = (
                "User password too long. "
                f"Maximum length is {USER_PASSWORD_MAX_LENGTH} characters."
            )
            raise UserPasswordTooLongError(msg)

    def _validate_age_min_value(self) -> None:
        if self._birth_date is not None:
            today = dt.datetime.now(dt.UTC).date()
            age_years = (today - relativedelta(self._birth_date)).year
            if age_years < USER_MIN_AGE_YEARS:
                msg = f"User must be at least {USER_MIN_AGE_YEARS} years old."
                raise UserAgeTooYoungError(msg)

    def get_skills(self) -> dict[SkillID, bool]:
        return self._skills

    def add_skills(self, new_skills: dict[SkillID, bool]) -> None:
        self._skills |= new_skills

        # Intentionally not using `sum(new_skills.values())`
        # because a skill with an already existing `skill_id` might be added
        self._primary_skills_quantity = sum(self._skills.values())

        self._validate_primary_skills_max_length()
        self._validate_skills_max_length()

    def remove_skills(self, skills_to_remove: set[SkillID]) -> None:
        self._primary_skills_quantity -= sum(
            self._skills.pop(skill_to_remove) for skill_to_remove in skills_to_remove
        )

        self._validate_skills_min_length()

    def get_links(self) -> dict[URL, UserLinkName]:
        return self._links

    def add_links(self, new_links: dict[URL, UserLinkName]) -> None:
        self._links |= new_links

        self._validate_links_max_length()

    def remove_links(self, links_to_remove: set[URL]) -> None:
        for link_url in links_to_remove:
            del self._links[link_url]

    def get_birth_date(self) -> dt.date | None:
        return self._birth_date
