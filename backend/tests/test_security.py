import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    ALGORITHM,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_hash() -> None:
    h = hash_password("secreta")
    assert h != "secreta"
    assert verify_password(h, "secreta")
    assert not verify_password(h, "otra")


def test_token_ida_y_vuelta() -> None:
    uid, hid = uuid.uuid4(), uuid.uuid4()
    data = decode_access_token(create_access_token(uid, hid, "gerente"))
    assert (data.user_id, data.hotel_id, data.role) == (uid, hid, "gerente")


def test_token_expirado() -> None:
    past = datetime.now(UTC) - timedelta(minutes=1)
    token = jwt.encode(
        {"sub": str(uuid.uuid4()), "hotel_id": None, "role": "gerente", "exp": past},
        settings.jwt_secret,
        algorithm=ALGORITHM,
    )
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_access_token(token)
