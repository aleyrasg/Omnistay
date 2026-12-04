"""Acceso a PostgreSQL y aislamiento por hotel.

Toda tabla de negocio hereda ``TenantMixin`` y lleva ``hotel_id``. Cuando una sesión tiene
``session.info["hotel_id"]`` (lo fija ``deps.tenant_session`` a partir del token), cada
SELECT, UPDATE y DELETE del ORM sobre esas tablas recibe el filtro ``hotel_id = ...``
de forma obligatoria: un módulo no puede olvidarlo.
"""

import uuid
from collections.abc import AsyncIterator
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, event, func
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    ORMExecuteState,
    Session,
    mapped_column,
    with_loader_criteria,
)

from app.core.config import settings

engine = create_async_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class TenantMixin:
    hotel_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"), index=True
    )


@event.listens_for(Session, "do_orm_execute")
def _filtrar_por_hotel(state: ORMExecuteState) -> None:
    hotel_id = state.session.info.get("hotel_id")
    if hotel_id is None:
        return
    if state.is_select or state.is_update or state.is_delete:
        state.statement = state.statement.options(
            with_loader_criteria(
                TenantMixin, lambda cls: cls.hotel_id == hotel_id, include_aliases=True
            )
        )


async def get_session() -> AsyncIterator[AsyncSession]:
    """Sesión sin filtro de hotel: solo para login y tareas de super admin."""
    async with SessionLocal() as session:
        yield session
