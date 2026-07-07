import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import ApplicationStatus, MessageType
from app.schemas.user import UserPublic


class ApplicationCreate(BaseModel):
    role_name: str | None = Field(default=None, max_length=64)
    cover_letter: str = ""
    cv_url: str | None = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    project_id: int
    role_name: str | None
    cover_letter: str
    cv_url: str | None
    status: ApplicationStatus
    applicant: UserPublic
    created_at: datetime
    conversation_id: int | None = None


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    conversation_id: int
    sender_id: uuid.UUID | None
    body: str
    message_type: MessageType
    attachment_url: str | None
    is_read: bool
    created_at: datetime


class MessageCreate(BaseModel):
    body: str = Field(min_length=1)
    attachment_url: str | None = None


class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    application_id: int
    project_id: int
    author_id: uuid.UUID
    applicant_id: uuid.UUID
    messages: list[MessageOut] = []
