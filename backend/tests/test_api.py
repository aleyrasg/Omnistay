import uuid

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.core.security import create_access_token
from app.main import app
from app.modules import MODULES, routers

client = TestClient(app)


def test_health() -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_los_diez_modulos_tienen_router() -> None:
    assert len(MODULES) == 10
    assert len(routers()) == 10


def test_login_publicado() -> None:
    assert "/auth/login" in app.openapi()["paths"]


def test_websocket_rechaza_token_invalido() -> None:
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect("/ws?token=no-es-un-jwt") as ws:
            ws.receive_text()
    assert exc.value.code == 1008


def test_websocket_rechaza_usuario_sin_hotel() -> None:
    token = create_access_token(uuid.uuid4(), None, "super_admin")
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(f"/ws?token={token}") as ws:
            ws.receive_text()
    assert exc.value.code == 1008
