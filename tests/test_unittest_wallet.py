import unittest
from unittest.mock import Mock, patch

from exceptions import InvalidRatingError
from models.ride import Ride
from models.wallet import FleetWallet
from strategies.fare import StandardFare
from strategies.payment import PaymentStrategy


class TestWalletAndRideUnittest(unittest.TestCase):

    def setUp(self) -> None:
        self.wallet = FleetWallet()
        self.mock_payment = Mock(spec=PaymentStrategy)
        self.mock_payment.pay.return_value = True
        self.ride = Ride("Aarav",10.0, StandardFare(15.0), self.mock_payment)
    

    def tearDown(self) -> None:
        self.wallet = None
    

    def test_initial_wallet_balance_is_zero(self) -> None:
        self.assertEqual(self.wallet.balance, 0.0)
    
    def test_deposit_fare_updates_balance_without_sleep(self) -> None:
        with patch("models.wallet.time.sleep") as mock_sleep:
            self.wallet.deposit_fare(150.0)
            self.wallet.deposit_fare(250.0)
        
        self.assertEqual(self.wallet.balance, 400.0)
        self.assertEqual(mock_sleep.call_count, 2)
    

    def test_negative_deposit_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.wallet.deposit_fare(-100.0)
    

    def test_ride_payment_marks_ride_as_paid(self) -> None:
        amount = self.ride.execute_payment()
        self.assertEqual(amount, 150.0)
        self.assertTrue(self.ride.is_paid)
        self.mock_payment.pay.assert_called_once_with(150.0)
    

    def test_invalid_rating_raises_domain_exception(self) -> None:
        with self.assertRaises(InvalidRatingError):
            self.ride.set_rating(6)
    

if __name__ == "__main__":
    unittest.main()