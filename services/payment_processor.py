from concurrent.futures import ThreadPoolExecutor
from models.ride import Ride
from models.wallet import FleetWallet

class PaymentProcessor:
    def __init__(self, wallet: FleetWallet, max_workers: int = 5):
        self.wallet = wallet
        self.max_workers = max_workers
    
    def _settle_single_ride(self, ride: Ride) -> None:
        paid_amount = ride.execute_payment()
        self.wallet.deposit_fare(paid_amount)
    
    def process_rides(self, rides: list[Ride]) -> None:
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            list(executor.map(self._settle_single_ride, rides))