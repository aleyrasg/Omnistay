import asyncio
from importlib import import_module

from alembic import context
from sqlalchemy.engine import Connection

from app.core import models  # noqa: F401  registra las tablas del núcleo
from app.core.db import Base, engine
from app.modules import MODULES

# Registra los modelos de cada módulo que ya tenga models.py.
for name in MODULES:
    try:
        import_module(f"app.modules.{name}.models")
    except ModuleNotFoundError as exc:
        if exc.name != f"app.modules.{name}.models":
            raise

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(url=str(engine.url), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def _run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    async with engine.connect() as connection:
        await connection.run_sync(_run)
    await engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
