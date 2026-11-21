"""Estado en tiempo real entre servidores.

Cada servidor del clúster mantiene sus propios WebSockets. Los cambios se publican en un
canal de Redis por hotel y todos los servidores los reenvían a sus clientes, de modo que
la API sigue siendo sin estado y el balanceador puede mandar a cada usuario a cualquier
servidor.
"""

from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._by_hotel: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, hotel_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self._by_hotel[hotel_id].add(ws)

    def disconnect(self, hotel_id: str, ws: WebSocket) -> None:
        self._by_hotel[hotel_id].discard(ws)

    async def broadcast_local(self, hotel_id: str, message: str) -> None:
        for ws in list(self._by_hotel[hotel_id]):
            await ws.send_text(message)

    # Pendiente (fase 1): suscriptor de Redis pub/sub que llama a broadcast_local
    # con cada evento publicado en el canal f"hotel:{hotel_id}:events".


manager = ConnectionManager()
