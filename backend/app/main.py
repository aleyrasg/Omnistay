import asyncio
import contextlib
from collections.abc import AsyncIterator

import jwt
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, status
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core import auth, realtime
from app.core.config import settings
from app.core.ratelimit import limiter
from app.core.security import decode_access_token
from app.modules import routers


@contextlib.asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    listener = asyncio.create_task(realtime.listen_forever())
    yield
    listener.cancel()


app = FastAPI(title="OmniStay API", version="0.1.0", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
for router in routers():
    app.include_router(router)


@app.get("/health", tags=["infra"])
async def health() -> dict[str, str]:
    """Lo revisan Caddy y Uptime Kuma para saber si la API responde."""
    return {"status": "ok"}


@app.websocket("/ws")
async def hotel_events(ws: WebSocket, token: str) -> None:
    """Eventos en tiempo real del hotel del usuario. El navegador no puede mandar
    encabezados en un WebSocket, por eso el JWT llega como ``?token=``."""
    try:
        user = decode_access_token(token)
    except jwt.InvalidTokenError:
        await ws.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    if user.hotel_id is None:
        await ws.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    hotel_id = str(user.hotel_id)
    await realtime.manager.connect(hotel_id, ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        realtime.manager.disconnect(hotel_id, ws)
