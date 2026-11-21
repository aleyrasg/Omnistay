"""Sesión de base de datos con el hotel activo fijado para Row-Level Security."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from functools import cache
from uuid import UUID

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker


@cache
def get_sessionmaker() -> sessionmaker[Session]:
    engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
    return sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def tenant_session(hotel_id: UUID) -> Iterator[Session]:
    """Abre una transacción en la que PostgreSQL solo deja ver filas de ``hotel_id``."""
    with get_sessionmaker().begin() as session:
        session.execute(
            text("SELECT set_config('app.hotel_id', :hid, true)"), {"hid": str(hotel_id)}
        )
        yield session
