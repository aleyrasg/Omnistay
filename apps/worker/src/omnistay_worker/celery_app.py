import os

from celery import Celery
from celery.schedules import crontab

broker = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
app = Celery("omnistay", broker=broker, backend=broker, include=["omnistay_worker.tasks"])
app.conf.timezone = "America/Mexico_City"

app.conf.beat_schedule = {
    "pronostico-insumos-nocturno": {
        "task": "omnistay_worker.tasks.forecast_supplies",
        "schedule": crontab(hour=2, minute=0),
    },
    "alertas-merma": {
        "task": "omnistay_worker.tasks.detect_shrinkage",
        "schedule": crontab(hour=3, minute=0),
    },
    "reentrenamiento-semanal": {
        "task": "omnistay_worker.tasks.retrain_models",
        "schedule": crontab(hour=4, minute=0, day_of_week="sunday"),
    },
}
