"""Los diez módulos de OmniStay. Cada uno es un paquete con su propio ``router``.

Para agregar endpoints a un módulo basta con usar su ``router``; ``app.main`` los registra todos.
"""

from importlib import import_module

from fastapi import APIRouter

MODULES = (
    "front_office",
    "housekeeping",
    "maintenance",
    "room_service",
    "inventory",
    "crm",
    "purchasing",
    "analytics",
    "guest_channel",
    "invoicing",
)


def routers() -> list[APIRouter]:
    return [import_module(f"app.modules.{name}.router").router for name in MODULES]
