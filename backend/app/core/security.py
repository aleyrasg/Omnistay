"""Contraseñas con Argon2 y tokens JWT de vida corta."""

import uuid
from datetime import UTC, datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from pydantic import BaseModel

from app.core.config import settings

_hasher = PasswordHasher()
ALGORITHM = "HS256"


class TokenData(BaseModel):
    user_id: uuid.UUID
    hotel_id: uuid.UUID | None
    role: str


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def create_access_token(user_id: uuid.UUID, hotel_id: uuid.UUID | None, role: str) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "hotel_id": str(hotel_id) if hotel_id else None,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expires_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=ALGORITHM)


def decode_access_token(token: str) -> TokenData:
    """Lanza ``jwt.InvalidTokenError`` si el token no es válido o ya expiró."""
    data = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
    return TokenData(
        user_id=uuid.UUID(data["sub"]),
        hotel_id=uuid.UUID(data["hotel_id"]) if data.get("hotel_id") else None,
        role=data["role"],
    )
