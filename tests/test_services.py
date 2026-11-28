from unittest.mock import Mock, patch
import pytest

from exceptions import PaymentFailedError
from models.ride import Ride
from models.wallet import FleetWallet
from services.fleet_manager import FleetManager
from services.notification_service import NotificationService
from services.payment_processor import PaymentProcessor
from strategies.fare import StandardFare


def test_notification_service_uses_mock_without_sleeping(
    sample_rides: list[Ride], mock_notifier: Mock
):
    service = NotificationService(notifier=mock_notifier, max_workers=2)
    service.notify_riders(sample_rides)

    assert mock_notifier.send.call_count == 2


def test_payment_processor_settles_all_rides(
    wallet: FleetWallet, sample_rides: list[Ride]
):
    with patch("models.wallet.time.sleep") as mock_sleep:
        processor = PaymentProcessor(wallet=wallet, max_workers=2)
        processor.process_rides(sample_rides)

    assert wallet.balance == 490.0
    assert mock_sleep.call_count == 2


def test_payment_processor_aborts_on_failed_payment(
    wallet: FleetWallet, mock_payment: Mock
):
    mock_payment.pay.return_value = False
    bad_ride = Ride("Kabir", 5.0, StandardFare(15.0), mock_payment)
    processor = PaymentProcessor(wallet=wallet)

    with pytest.raises(PaymentFailedError):
        processor.process_rides([bad_ride])

    assert wallet.balance == 0.0


def test_fleet_manager_metrics(fleet: FleetManager, sample_rides: list[Ride]):
    sample_rides[0].set_rating(5)  # Rate only the first ride; second stays None
    for ride in sample_rides:
        fleet.add_ride(ride)

    assert len(fleet) == 2
    assert fleet.total_earnings() == 490.0
    assert fleet.average_rating() == 5.0
