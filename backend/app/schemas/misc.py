import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import NotificationType, StarTxnReason


class NewsBase(BaseModel):
    title: str = Field(max_length=255)
    body: str
    cover_url: str | None = None
    is_published: bool = True


class NewsCreate(NewsBase):
    pass


class NewsUpdate(BaseModel):
    title: str | None = None
    body: str | None = None
    cover_url: str | None = None
    is_published: bool | None = None


class NewsOut(NewsBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    type: NotificationType
    title: str
    body: str
    link: str | None
    is_read: bool
    created_at: datetime


class StarTransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    amount: int
    balance_after: int
    reason: StarTxnReason
    note: str | None
    created_at: datetime


class BalanceOut(BaseModel):
    balance_stars: int
    star_price_rub: int


class PurchaseRequest(BaseModel):
    amount: int = Field(ge=1, le=1000)


class UploadResponse(BaseModel):
    url: str


class AdminUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: str
    username: str
    is_active: bool
    is_hidden: bool
    balance_stars: int
    created_at: datetime
