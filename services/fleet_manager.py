import threading
from models.wallet import FleetWallet
 

class FleetManager:
    def __init__(self, city: str):
        self.city = city
        self.rides = []
    
    def add_ride(self, ride) -> None:
        self.rides.append(ride)

    def remove_ride(self, ride) -> None:
        if ride in self.rides:
            self.rides.remove(ride)

    def __len__(self) -> int:
        return len(self.rides)
    
    def total_earnings(self) -> float:
        return sum(ride.calculate_fare() for ride in self.rides)
    
    def average_rating(self) -> float:
        rated_rides = [r.rating for r in self.rides if r.rating is not None]
        return sum(rated_rides) / len(rated_rides) if rated_rides else 0.0
    
