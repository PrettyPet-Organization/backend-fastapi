from bcrypt import checkpw, gensalt, hashpw

from backend_fastapi.domain.entities.user.types_.password_hash import UserPasswordHash


def hash_user_password(raw_password: str) -> UserPasswordHash:
    return UserPasswordHash(hashpw(raw_password.encode(), gensalt()))


def verify_user_password(raw_password: str, password_hash: UserPasswordHash) -> bool:
    return checkpw(raw_password.encode(), password_hash)
