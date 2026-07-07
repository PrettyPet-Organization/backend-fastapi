import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.enums import DevFormat, ProjectStatus, ProjectType
from app.schemas.user import UserPublic


class RoleSlotIn(BaseModel):
    role_name: str = Field(max_length=64)
    needed_count: int = Field(ge=1, le=10)


class RoleSlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role_name: str
    needed_count: int
    filled_count: int
    available_count: int


class ParticipantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    role_name: str | None = None
    is_author: bool
    user: UserPublic


class ProjectCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = ""
    project_type: ProjectType = ProjectType.basic
    dev_format: DevFormat | None = None
    participants_min: int = Field(default=2, ge=2, le=10)
    participants_max: int = Field(default=10, ge=2, le=10)
    start_date: datetime
    idea: str | None = None
    tech_spec: str | None = None
    role_slots: list[RoleSlotIn] = []

    @model_validator(mode="after")
    def _validate(self) -> "ProjectCreate":
        if self.participants_max < self.participants_min:
            raise ValueError("participants_max должен быть не меньше participants_min")
        if self.project_type == ProjectType.basic and self.dev_format is None:
            raise ValueError("Для базового проекта нужно указать формат разработки")
        return self


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    description: str | None = None
    dev_format: DevFormat | None = None
    status: ProjectStatus | None = None
    idea: str | None = None
    tech_spec: str | None = None
    start_date: datetime | None = None


class ProjectShort(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    status: ProjectStatus
    project_type: ProjectType
    participants_count: int
    needed_count: int


class ProjectDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    project_type: ProjectType
    dev_format: DevFormat | None
    status: ProjectStatus
    idea: str | None
    tech_spec: str | None
    participants_min: int
    participants_max: int
    participants_count: int
    needed_count: int
    start_date: datetime
    deadline: datetime | None
    placement_expires_at: datetime
    creator_id: uuid.UUID
    creator: UserPublic
    role_slots: list[RoleSlotOut]
    participants: list[ParticipantOut]
