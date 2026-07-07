import random
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.schemas.user import (
    AwardOut,
    ProfileCompletion,
    UserProfile,
    UserSkillOut,
)
from app.services.profile import (
    PROFILE_THRESHOLD,
    WARNING_MESSAGE,
    compute_profile_completion,
)

_ADJECTIVES = [
    "happy", "brave", "clever", "fuzzy", "sunny", "lucky", "swift", "calm",
    "fluffy", "merry", "cozy", "witty", "noble", "jolly", "bright",
]
_ANIMALS = [
    "panda", "otter", "fox", "koala", "puppy", "kitten", "hedgehog",
    "raccoon", "bunny", "corgi", "duckling", "lemur", "hamster",
]


async def load_full_user(db: AsyncSession, user_id: uuid.UUID) -> User | None:
    result = await db.execute(
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.roles),
            selectinload(User.skills),
            selectinload(User.awards),
        )
    )
    return result.scalar_one_or_none()


async def generate_username(db: AsyncSession) -> str:
    for _ in range(20):
        candidate = (
            f"{random.choice(_ADJECTIVES)}_{random.choice(_ANIMALS)}_"
            f"{random.randint(1000, 9999)}"
        )
        exists = await db.scalar(select(User.id).where(User.username == candidate))
        if exists is None:
            return candidate
    return f"user_{random.randint(10_000_000, 99_999_999)}"


def serialize_profile(user: User) -> UserProfile:
    completion = compute_profile_completion(user)
    return UserProfile(
        id=user.id,
        email=user.email,
        username=user.username,
        account_type=user.account_type,
        is_hidden=user.is_hidden,
        full_name=user.full_name,
        age=user.age,
        gender=user.gender,
        bio=user.bio,
        stack=user.stack,
        avatar_url=user.avatar_url,
        cv_url=user.cv_url,
        balance_stars=user.balance_stars,
        profile_completion=completion,
        roles=sorted(user.role_names, key=lambda r: r.value),
        skills=[
            UserSkillOut(skill_id=s.skill_id, name=s.skill.name, level=s.level)
            for s in user.skills
        ],
        awards=[
            AwardOut(
                code=a.award_type.code,
                title=a.award_type.title,
                description=a.award_type.description,
                icon=a.award_type.icon,
                tier=a.award_type.tier,
            )
            for a in user.awards
        ],
    )


def profile_completion_info(user: User) -> ProfileCompletion:
    completion = compute_profile_completion(user)
    needs_attention = completion < PROFILE_THRESHOLD
    return ProfileCompletion(
        completion=completion,
        needs_attention=needs_attention,
        message=WARNING_MESSAGE if needs_attention else None,
    )
