from unittest.mock import Mock
import pytest

from models.ride import Ride
from models.wallet import FleetWallet
from services.fleet_manager import FleetManager
from strategies.fare import LuxuryFare, StandardFare
from strategies.notification import Notifier
from strategies.payment import PaymentStrategy


@pytest.fixture
def wallet() -> FleetWallet:
    return FleetWallet()


@pytest.fixture
def fleet() -> FleetManager:
    return FleetManager("Chandigarh")


@pytest.fixture
def mock_payment() -> Mock:
    payment = Mock(spec=PaymentStrategy)
    payment.pay.return_value = True
    return payment


@pytest.fixture
def mock_notifier() -> Mock:
    return Mock(spec=Notifier)


@pytest.fixture
def sample_rides(mock_payment: Mock) -> list[Ride]:
    return [
        Ride("Aarav", 10.0, StandardFare(15.0), mock_payment),       # ₹150.0
        Ride("Diya", 12.0, LuxuryFare(20.0, 100.0), mock_payment),  # ₹340.0
    ]
