from app.models.user import User

# Each filled field contributes towards 100%.
PROFILE_FIELDS_WEIGHTS = {
    "email": 10,
    "username": 10,
    "full_name": 15,
    "age": 10,
    "gender": 5,
    "bio": 10,
    "stack": 10,
    "avatar_url": 15,
    "cv_url": 15,
}

PROFILE_THRESHOLD = 30

WARNING_MESSAGE = (
    "Ваш профиль заполнен менее чем на 30%. Заполненный профиль помогает другим "
    "участникам и авторам проектов доверять вам, повышает шанс принятия заявок, "
    "открывает доступ к наградам и делает рекомендации проектов точнее. "
    "Рекомендуем уделить пару минут и дозаполнить профиль."
)


def compute_profile_completion(user: User) -> int:
    total = sum(PROFILE_FIELDS_WEIGHTS.values())
    earned = 0
    for field, weight in PROFILE_FIELDS_WEIGHTS.items():
        value = getattr(user, field, None)
        if value not in (None, ""):
            earned += weight
    # Having at least one skill gives a small implicit boost capped at 100.
    # Read from __dict__ to avoid triggering a lazy load in async contexts where
    # the relationship may not have been eagerly loaded.
    loaded_skills = user.__dict__.get("skills")
    if loaded_skills:
        earned = min(earned + 5, total)
    return round(earned / total * 100)
