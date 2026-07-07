import uuid

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import AsyncSessionLocal
from app.core.deps import CurrentUser, DbSession
from app.core.security import decode_token
from app.models.application import Conversation, Message
from app.models.enums import MessageType, NotificationType
from app.models.user import User
from app.schemas.application import ConversationOut, MessageCreate, MessageOut
from app.services.notifications import notify
from app.ws.manager import chat_manager

router = APIRouter(tags=["chat"])


def _is_member(conversation: Conversation, user_id: uuid.UUID) -> bool:
    return user_id in (conversation.author_id, conversation.applicant_id)


@router.get("/conversations/mine", response_model=list[ConversationOut])
async def my_conversations(
    current: CurrentUser, db: DbSession
) -> list[ConversationOut]:
    result = await db.execute(
        select(Conversation)
        .where(
            or_(
                Conversation.author_id == current.id,
                Conversation.applicant_id == current.id,
            )
        )
        .options(selectinload(Conversation.messages))
        .order_by(Conversation.updated_at.desc())
    )
    return [
        ConversationOut.model_validate(c) for c in result.scalars().unique().all()
    ]


@router.get("/conversations/{conversation_id}", response_model=ConversationOut)
async def get_conversation(
    conversation_id: int, current: CurrentUser, db: DbSession
) -> ConversationOut:
    conversation = await _load_conversation(db, conversation_id)
    if conversation is None or not _is_member(conversation, current.id):
        raise HTTPException(status_code=404, detail="Чат не найден")
    return ConversationOut.model_validate(conversation)


@router.post(
    "/conversations/{conversation_id}/messages", response_model=MessageOut
)
async def post_message(
    conversation_id: int,
    payload: MessageCreate,
    current: CurrentUser,
    db: DbSession,
) -> MessageOut:
    conversation = await db.get(Conversation, conversation_id)
    if conversation is None or not _is_member(conversation, current.id):
        raise HTTPException(status_code=404, detail="Чат не найден")
    message = await _persist_and_broadcast(
        db, conversation, current.id, payload.body, payload.attachment_url
    )
    return MessageOut.model_validate(message)


async def _load_conversation(
    db: AsyncSession, conversation_id: int
) -> Conversation | None:
    result = await db.execute(
        select(Conversation)
        .where(Conversation.id == conversation_id)
        .options(selectinload(Conversation.messages))
    )
    return result.scalar_one_or_none()


async def _persist_and_broadcast(
    db: AsyncSession,
    conversation: Conversation,
    sender_id: uuid.UUID,
    body: str,
    attachment_url: str | None,
) -> Message:
    message = Message(
        conversation_id=conversation.id,
        sender_id=sender_id,
        body=body,
        message_type=MessageType.text,
        attachment_url=attachment_url,
    )
    db.add(message)
    await db.flush()

    recipient = (
        conversation.applicant_id
        if sender_id == conversation.author_id
        else conversation.author_id
    )
    await notify(
        db,
        recipient,
        NotificationType.new_message,
        title="Новое сообщение",
        body=body[:120],
        link=f"/chat/{conversation.id}",
    )
    await db.commit()
    await db.refresh(message)

    await chat_manager.publish(
        conversation.id, MessageOut.model_validate(message).model_dump(mode="json")
    )
    return message


@router.websocket("/ws/chat/{conversation_id}")
async def chat_ws(websocket: WebSocket, conversation_id: int) -> None:
    token = websocket.query_params.get("token")
    payload = decode_token(token) if token else None
    if payload is None or payload.get("type") != "access":
        await websocket.close(code=4401)
        return
    try:
        user_id = uuid.UUID(payload["sub"])
    except (KeyError, ValueError):
        await websocket.close(code=4401)
        return

    async with AsyncSessionLocal() as db:
        conversation = await db.get(Conversation, conversation_id)
        if conversation is None or not _is_member(conversation, user_id):
            await websocket.close(code=4404)
            return
        user = await db.get(User, user_id)
        if user is None:
            await websocket.close(code=4401)
            return

    await chat_manager.connect(conversation_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            body = (data or {}).get("body", "").strip()
            if not body:
                continue
            attachment_url = (data or {}).get("attachment_url")
            async with AsyncSessionLocal() as db:
                conversation = await db.get(Conversation, conversation_id)
                if conversation is None or not _is_member(conversation, user_id):
                    break
                await _persist_and_broadcast(
                    db, conversation, user_id, body, attachment_url
                )
    except WebSocketDisconnect:
        pass
    finally:
        chat_manager.disconnect(conversation_id, websocket)
