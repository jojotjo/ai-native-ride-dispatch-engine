from unittest.mock import Mock
import pytest

from exceptions import InvalidRatingError, InvalidRideDataError, PaymentFailedError
from models.ride import Ride
from strategies.fare import StandardFare


@pytest.mark.parametrize("bad_distance", [0, -5.5])
def test_ride_rejects_non_positive_distance(bad_distance, mock_payment: Mock):
    with pytest.raises(InvalidRideDataError):
        Ride("Aarav", bad_distance, StandardFare(15.0), mock_payment)


@pytest.mark.parametrize("bad_rating", [0, 6, -2])
def test_set_rating_rejects_out_of_bounds(bad_rating, mock_payment: Mock):
    ride = Ride("Aarav", 10.0, StandardFare(15.0), mock_payment)
    with pytest.raises(InvalidRatingError):
        ride.set_rating(bad_rating)


def test_execute_payment_is_idempotent(mock_payment: Mock):
    ride = Ride("Aarav", 10.0, StandardFare(15.0), mock_payment)

    first_amount = ride.execute_payment()
    second_amount = ride.execute_payment()  # Called a second time

    assert first_amount == 150.0
    assert second_amount == 150.0
    assert ride.is_paid is True
    # Proves the external payment gateway was only charged ONCE
    mock_payment.pay.assert_called_once_with(150.0)


def test_execute_payment_raises_error_when_declined(mock_payment: Mock):
    mock_payment.pay.return_value = False
    ride = Ride("Aarav", 10.0, StandardFare(15.0), mock_payment)

    with pytest.raises(PaymentFailedError):
        ride.execute_payment()

    assert ride.is_paid is False
