import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import AccountType, Gender, PlatformRoleName, SkillLevel


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class UserSkillOut(BaseModel):
    skill_id: int
    name: str
    level: SkillLevel


class AwardOut(BaseModel):
    code: str
    title: str
    description: str
    icon: str
    tier: str


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    username: str
    full_name: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    account_type: AccountType


class UserProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: str
    username: str
    account_type: AccountType
    is_hidden: bool
    full_name: str | None = None
    age: int | None = None
    gender: Gender | None = None
    bio: str | None = None
    stack: str | None = None
    avatar_url: str | None = None
    cv_url: str | None = None
    balance_stars: int
    profile_completion: int = 0
    roles: list[PlatformRoleName] = []
    skills: list[UserSkillOut] = []
    awards: list[AwardOut] = []


class ProfileStep2(BaseModel):
    full_name: str | None = Field(default=None, max_length=255)
    age: int | None = Field(default=None, ge=14, le=120)
    gender: Gender | None = None
    bio: str | None = None
    stack: str | None = None


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, max_length=64)
    full_name: str | None = None
    age: int | None = Field(default=None, ge=14, le=120)
    gender: Gender | None = None
    bio: str | None = None
    stack: str | None = None
    is_hidden: bool | None = None


class SkillAssign(BaseModel):
    skill_id: int
    level: SkillLevel = SkillLevel.beginner


class ProfileCompletion(BaseModel):
    completion: int
    needs_attention: bool
    message: str | None = None
