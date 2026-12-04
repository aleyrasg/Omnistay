"""Tablas del núcleo: hoteles y usuarios. Las de cada módulo viven en su paquete."""

import uuid
from enum import StrEnum

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, TimestampMixin


class Role(StrEnum):
    RECEPCION = "recepcion"
    CAMARISTA = "camarista"
    AMA_DE_LLAVES = "ama_de_llaves"
    TECNICO = "tecnico"
    COCINA = "cocina"
    GERENTE = "gerente"
    SUPER_ADMIN = "super_admin"


class Hotel(TimestampMixin, Base):
    __tablename__ = "hotels"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200))
    timezone: Mapped[str] = mapped_column(String(64), default="America/Mexico_City")


class User(TimestampMixin, Base):
    """Personal del hotel. No usa ``TenantMixin``: el login busca por correo entre hoteles
    y el super admin no pertenece a ninguno (``hotel_id`` nulo)."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    hotel_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"), index=True
    )
    email: Mapped[str] = mapped_column(String(320), unique=True)
    full_name: Mapped[str] = mapped_column(String(200))
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(32))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
