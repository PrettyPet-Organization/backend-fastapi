from uuid import uuid7

from backend_fastapi.domain.entities.user.types_.id_ import UserID


def generate_user_id() -> UserID:
    return UserID(uuid7())
