"""Tareas programadas. Leen de la réplica de lectura, llaman a omnistay_ml y guardan resultados."""

from omnistay_worker.celery_app import app


@app.task
def forecast_supplies() -> None:
    """Pronóstico de consumo de insumos de los próximos 14 días por hotel."""


@app.task
def detect_shrinkage() -> None:
    """Compara consumo real contra esperado; alerta si el residuo supera 2σ varios días."""


@app.task
def retrain_models() -> None:
    """Reentrena y reemplaza el modelo solo si mejora el error (champion/challenger)."""
