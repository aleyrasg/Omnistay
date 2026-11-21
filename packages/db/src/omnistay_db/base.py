"""Clases base de los modelos.

Toda tabla de negocio hereda ``TenantMixin``: lleva ``hotel_id`` y queda cubierta por
la política de Row-Level Security que filtra por ``current_setting('app.hotel_id')``.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class TenantMixin:
    hotel_id: Mapped[UUID] = mapped_column(ForeignKey("hotels.id"), index=True)
