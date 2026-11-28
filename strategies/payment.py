from abc import ABC, abstractmethod
import time

class PaymentStrategy(ABC):
    """Contract for all payment gateway strategies."""

    @abstractmethod
    def pay(self, amount: float) -> bool:
        pass


class UPIPayment(PaymentStrategy):
    def __init__(self, upi_id: str):
        self.upi_id = upi_id
    
    def pay(self, amount: float) -> bool:
        if "@" not in self.upi_id:
            return False
        print(f"[UPI] Processing ₹{amount:.2f} via {self.upi_id}...")
        time.sleep(0.2)
        return True
    
class CardPayment(PaymentStrategy):
    def __init__(self, card_last_four: str):
        self.card_last_four = card_last_four
    
    def pay(self, amount: float) -> bool:
        if len(self.card_last_four) != 4 or not self.card_last_four.isdigit():
            return False
        print(f"[CARD] Charging \u20B9{amount:.2f} to card ending in {self.card_last_four}...")
        time.sleep(0.2)
        return True
    