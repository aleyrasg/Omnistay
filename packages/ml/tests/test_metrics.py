import math

import pytest

from omnistay_ml.metrics import bias, pinball_loss, wape


def test_wape_perfect_forecast_is_zero() -> None:
    assert wape([3, 0, 5], [3, 0, 5]) == 0


def test_wape_handles_zero_days() -> None:
    assert wape([0, 0, 10], [1, 0, 9]) == pytest.approx(0.2)


def test_wape_all_zero_is_nan() -> None:
    assert math.isnan(wape([0, 0], [1, 1]))


def test_pinball_penalizes_underforecast_more_at_high_quantile() -> None:
    under = pinball_loss([10], [8], 0.9)
    over = pinball_loss([10], [12], 0.9)
    assert under > over


def test_bias_sign() -> None:
    assert bias([10, 10], [12, 12]) > 0
    assert bias([10, 10], [8, 8]) < 0
