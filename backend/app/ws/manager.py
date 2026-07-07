import asyncio
import json
import logging
from collections import defaultdict

from fastapi import WebSocket

from app.core.redis_client import get_redis

logger = logging.getLogger("prettypet.ws")

CHAT_CHANNEL = "prettypet:chat"


class ChatManager:
    """In-memory connection registry backed by Redis pub/sub for fan-out
    across multiple API workers."""

    def __init__(self) -> None:
        self._connections: dict[int, set[WebSocket]] = defaultdict(set)
        self._listener_task: asyncio.Task | None = None

    async def start(self) -> None:
        if self._listener_task is None:
            self._listener_task = asyncio.create_task(self._listen())

    async def stop(self) -> None:
        if self._listener_task is not None:
            self._listener_task.cancel()
            self._listener_task = None

    async def connect(self, conversation_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[conversation_id].add(websocket)

    def disconnect(self, conversation_id: int, websocket: WebSocket) -> None:
        self._connections[conversation_id].discard(websocket)
        if not self._connections[conversation_id]:
            self._connections.pop(conversation_id, None)

    async def publish(self, conversation_id: int, payload: dict) -> None:
        redis = get_redis()
        await redis.publish(
            CHAT_CHANNEL,
            json.dumps({"conversation_id": conversation_id, "payload": payload}),
        )

    async def _send_local(self, conversation_id: int, payload: dict) -> None:
        dead: list[WebSocket] = []
        for ws in self._connections.get(conversation_id, set()):
            try:
                await ws.send_json(payload)
            except Exception:  # noqa: BLE001
                dead.append(ws)
        for ws in dead:
            self.disconnect(conversation_id, ws)

    async def _listen(self) -> None:
        redis = get_redis()
        pubsub = redis.pubsub()
        await pubsub.subscribe(CHAT_CHANNEL)
        try:
            async for message in pubsub.listen():
                if message is None or message.get("type") != "message":
                    continue
                try:
                    data = json.loads(message["data"])
                    await self._send_local(data["conversation_id"], data["payload"])
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Failed to dispatch chat message: %s", exc)
        except asyncio.CancelledError:
            await pubsub.unsubscribe(CHAT_CHANNEL)
            raise


chat_manager = ChatManager()
