"""Tareas programadas. Por ahora solo registran que corrieron; cada módulo las completa."""

import logging

from app.workers.celery_app import celery_app

log = logging.getLogger(__name__)


@celery_app.task
def compute_daily_metrics() -> None:
    """Analytics: KPIs del día anterior en daily_metrics."""
    log.info("compute_daily_metrics: pendiente de implementar")


@celery_app.task
def forecast_supplies() -> None:
    """Analytics: pronóstico de insumos a 14 días, sugerencias de compra y alertas de merma."""
    log.info("forecast_supplies: pendiente de implementar")


@celery_app.task
def retrain_models() -> None:
    """Analytics: reentrenamiento semanal; un modelo nuevo solo reemplaza al anterior si mejora."""
    log.info("retrain_models: pendiente de implementar")


@celery_app.task
def send_daily_report() -> None:
    """Analytics: reporte de las 8:00 por WhatsApp y correo."""
    log.info("send_daily_report: pendiente de implementar")


@celery_app.task
def backup_database() -> None:
    """pg_dump diario comprimido a R2 con retención de 14 días (ver infra/scripts/backup.sh)."""
    log.info("backup_database: pendiente de implementar")
