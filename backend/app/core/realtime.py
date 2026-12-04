"""Estado en tiempo real.

Cada cambio (habitación, pedido, tarea) se publica en el canal de Redis ``hotel:{hotel_id}``.
Cada proceso de la API escucha esos canales y reenvía el evento a los WebSockets que tiene
abiertos para ese hotel. Así la API no guarda estado propio y puede haber varias copias.
"""

import asyncio
import json
import logging
import uuid
from collections import defaultdict
from typing import Any

import redis.asyncio as redis
from fastapi import WebSocket

from app.core.config import settings

log = logging.getLogger(__name__)
CHANNEL_PREFIX = "hotel:"


def channel(hotel_id: uuid.UUID | str) -> str:
    return f"{CHANNEL_PREFIX}{hotel_id}"


class ConnectionManager:
    def __init__(self) -> None:
        self._by_hotel: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, hotel_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self._by_hotel[hotel_id].add(ws)

    def disconnect(self, hotel_id: str, ws: WebSocket) -> None:
        self._by_hotel[hotel_id].discard(ws)

    async def send_local(self, hotel_id: str, message: str) -> None:
        for ws in list(self._by_hotel.get(hotel_id, ())):
            try:
                await ws.send_text(message)
            except Exception:  # cliente desconectado a medio envío
                self.disconnect(hotel_id, ws)


manager = ConnectionManager()
_redis = redis.from_url(settings.redis_url, decode_responses=True)


async def publish(hotel_id: uuid.UUID | str, event: str, data: dict[str, Any]) -> None:
    """Lo usan los módulos para avisar un cambio a todos los clientes del hotel."""
    await _redis.publish(channel(hotel_id), json.dumps({"event": event, "data": data}))


async def listen_forever() -> None:
    """Reenvía a los WebSockets locales lo que se publica en Redis. Se reconecta si Redis cae."""
    while True:
        try:
            pubsub = _redis.pubsub()
            await pubsub.psubscribe(f"{CHANNEL_PREFIX}*")
            async for msg in pubsub.listen():
                if msg["type"] == "pmessage":
                    hotel_id = msg["channel"].removeprefix(CHANNEL_PREFIX)
                    await manager.send_local(hotel_id, msg["data"])
        except asyncio.CancelledError:
            raise
        except Exception:
            log.warning("Sin conexión a Redis Pub/Sub; reintento en 5 s", exc_info=True)
            await asyncio.sleep(5)
