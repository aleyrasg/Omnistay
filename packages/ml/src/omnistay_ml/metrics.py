"""Métricas de evaluación del protocolo (sección 4.7): WAPE, pérdida pinball y sesgo."""

import numpy as np
from numpy.typing import ArrayLike


def wape(y_true: ArrayLike, y_pred: ArrayLike) -> float:
    """Error absoluto total relativo al consumo total. Robusto a días sin consumo."""
    yt, yp = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    total = np.abs(yt).sum()
    if total == 0:
        return float("nan")
    return float(np.abs(yt - yp).sum() / total)


def pinball_loss(y_true: ArrayLike, y_pred: ArrayLike, quantile: float) -> float:
    """Pérdida pinball para un cuantil (0.5, 0.75, 0.9 = escenarios P50, P75, P90)."""
    if not 0 < quantile < 1:
        raise ValueError("quantile debe estar entre 0 y 1")
    diff = np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)
    return float(np.mean(np.maximum(quantile * diff, (quantile - 1) * diff)))


def bias(y_true: ArrayLike, y_pred: ArrayLike) -> float:
    """Sesgo relativo: positivo si el modelo sobrestima, negativo si subestima."""
    yt, yp = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    total = yt.sum()
    if total == 0:
        return float("nan")
    return float((yp - yt).sum() / total)
