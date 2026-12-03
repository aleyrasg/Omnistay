"""Interfaces de los servicios externos.

Cada proveedor (WhatsApp, correo, PAC, pagos, clima, almacenamiento) se usa a través de una
de estas interfaces. La implementación concreta —modo prueba o producción— se elige por
configuración, así cambiar de proveedor no toca la lógica de los módulos.
"""

from datetime import date
from typing import Any, Protocol


class EmailSender(Protocol):  # Resend
    async def send(self, to: str, subject: str, html: str) -> None: ...


class WhatsAppSender(Protocol):  # Meta WhatsApp Cloud API
    async def send_text(self, to: str, text: str) -> None: ...
    async def send_template(self, to: str, template: str, params: list[str]) -> None: ...


class InvoiceProvider(Protocol):  # Facturama (PAC)
    async def stamp(self, cfdi: dict[str, Any]) -> dict[str, Any]: ...
    async def cancel(self, uuid: str, reason: str) -> None: ...


class PaymentProvider(Protocol):  # Mercado Pago
    async def create_checkout(self, folio_id: str, amount: float, description: str) -> str: ...


class WeatherProvider(Protocol):  # Open-Meteo
    async def daily_forecast(self, lat: float, lon: float, days: int) -> list[dict[str, Any]]: ...
    async def daily_history(
        self, lat: float, lon: float, start: date, end: date
    ) -> list[dict[str, Any]]: ...


class ObjectStorage(Protocol):  # Cloudflare R2 (API S3)
    def presigned_upload_url(self, key: str, content_type: str, expires_s: int = 600) -> str: ...
