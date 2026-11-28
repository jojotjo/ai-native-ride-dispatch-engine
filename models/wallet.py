import threading
import time


class FleetWallet:
    """Thread-safe ledger holding settled fleet earnings."""

    def __init__(self):
        self._balance: float = 0.0
        self._lock = threading.Lock()

    @property
    def balance(self) -> float:
        with self._lock:
            return round(self._balance, 2)

    def deposit_fare(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("Cannot deposit a negative amount into FleetWallet.")

        with self._lock:
            temp = self._balance
            time.sleep(0.01)
            self._balance = temp + amount
