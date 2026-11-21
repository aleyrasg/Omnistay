from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from omnistay_api.realtime import manager
from omnistay_api.settings import settings

app = FastAPI(title="OmniStay API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["infra"])
def health() -> dict[str, str]:
    """Revisión de salud que usa el balanceador para sacar servidores que fallan."""
    return {"status": "ok"}


@app.websocket("/ws/hotels/{hotel_id}")
async def hotel_events(ws: WebSocket, hotel_id: str) -> None:
    # Pendiente: validar el JWT y que el usuario pertenezca a hotel_id.
    await manager.connect(hotel_id, ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(hotel_id, ws)


# Cada módulo expone su router y se registra aquí, por ejemplo:
# from omnistay_api.modules.front_office.router import router as front_office
# app.include_router(front_office, prefix="/front-office", tags=["front_office"])
