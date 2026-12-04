from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "omnistay",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    timezone=settings.timezone,
    task_default_queue="default",
    # Colas del documento de stack: ia (entrenamiento y pronósticos), notificaciones y default.
    task_routes={
        "app.workers.tasks.forecast_*": {"queue": "ia"},
        "app.workers.tasks.retrain_*": {"queue": "ia"},
        "app.workers.tasks.send_*": {"queue": "notificaciones"},
    },
    beat_schedule={
        "metricas-diarias": {
            "task": "app.workers.tasks.compute_daily_metrics",
            "schedule": crontab(hour=1, minute=0),
        },
        "pronostico-insumos": {
            "task": "app.workers.tasks.forecast_supplies",
            "schedule": crontab(hour=2, minute=0),
        },
        "respaldo-postgres": {
            "task": "app.workers.tasks.backup_database",
            "schedule": crontab(hour=3, minute=30),
        },
        "reporte-diario": {
            "task": "app.workers.tasks.send_daily_report",
            "schedule": crontab(hour=8, minute=0),
        },
        "reentrenamiento-semanal": {
            "task": "app.workers.tasks.retrain_models",
            "schedule": crontab(hour=4, minute=0, day_of_week="sunday"),
        },
    },
)
