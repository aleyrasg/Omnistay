"""Capa de datos compartida por la API, el worker y el generador sintético."""

from omnistay_db.base import Base, TenantMixin, TimestampMixin

__all__ = ["Base", "TenantMixin", "TimestampMixin"]
