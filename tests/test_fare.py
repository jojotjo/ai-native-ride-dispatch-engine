import pytest
from strategies.fare import LuxuryFare, StandardFare, SurgeDecorator


@pytest.mark.parametrize(
    "strategy, distance, expected",
    [
        (StandardFare(15.0), 10.0, 150.0),
        (StandardFare(15.0), 0.0, 0.0),
        (LuxuryFare(20.0, 100.0), 12.0, 340.0),
        (SurgeDecorator(StandardFare(15.0), multiplier=1.5), 10.0, 225.0),
        (SurgeDecorator(LuxuryFare(20.0, 100.0), multiplier=2.0), 5.0, 400.0),
    ],
)
def test_fare_calculations(strategy, distance, expected):
    assert strategy.calculate(distance) == expected


def test_surge_decorator_rejects_multiplier_below_one():
    with pytest.raises(ValueError, match="less than 1.0"):
        SurgeDecorator(StandardFare(15.0), multiplier=0.8)
