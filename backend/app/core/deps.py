"""Dependencias de FastAPI: usuario actual, roles y sesión filtrada por hotel."""

from collections.abc import AsyncIterator, Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import SessionLocal
from app.core.models import Role
from app.core.security import TokenData, decode_access_token

_bearer = HTTPBearer(auto_error=False)


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> TokenData:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Falta el token")
    try:
        return decode_access_token(credentials.credentials)
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido o expirado") from exc


def require_roles(*roles: Role) -> Callable[[TokenData], TokenData]:
    """Uso: ``user = Depends(require_roles(Role.GERENTE, Role.RECEPCION))``."""

    def _check(user: TokenData = Depends(current_user)) -> TokenData:
        if user.role != Role.SUPER_ADMIN and user.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Rol sin permiso")
        return user

    return _check


async def tenant_session(user: TokenData = Depends(current_user)) -> AsyncIterator[AsyncSession]:
    """Sesión en la que todas las consultas quedan limitadas al hotel del usuario."""
    if user.hotel_id is None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "El usuario no pertenece a un hotel")
    async with SessionLocal() as session:
        session.info["hotel_id"] = user.hotel_id
        yield session
