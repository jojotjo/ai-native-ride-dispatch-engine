from typing import TYPE_CHECKING, Optional
import uuid

from exceptions import InvalidRatingError, InvalidRideDataError, PaymentFailedError

if TYPE_CHECKING:
    from stratgies.fare import FareStrategy
    from stratgies.payment import PaymentStrategy


class Ride:

    def __init__(
        self,
        rider_name: str,
        distance_km: float,
        fare_strategy: "FareStrategy",
        payment_strategy: "PaymentStrategy",
    ):
        if distance_km <= 0:
            raise InvalidRideDataError("Ride distance must be greater than 0 km.")

        self.ride_id: str = str(uuid.uuid4())[:8]
        self.rider_name: str= rider_name
        self._distance_km: float = distance_km
        self.fare_strategy: "FareStrategy" = fare_strategy
        self.payment_strategy: "PaymentStrategy" = payment_strategy
        self._rating: Optional[int] = None # private attribute for all ride types
        self.is_paid: bool = False
    
    @property
    def distance_km(self) -> float:
        return self._distance_km
    
    @property
    def rating(self) -> Optional[int]:
        return self._rating
    
    def set_rating(self, rating: int) -> None:
        if not (1 <= rating <= 5):
            raise InvalidRatingError(f"Invalid rating {rating}: must be between 1 and 5.")
        self._rating = rating

    def calculate_fare(self) -> float:
        return round(self.fare_strategy.calculate(self._distance_km), 2)

    def execute_payment(self) -> float:
        if self.is_paid:
            return self.calculate_fare()
        
        amount = self.calculate_fare()
        if not self.payment_strategy.pay(amount):
            raise PaymentFailedError(f"Payment of {amount:.2f} failed for ride {self.ride_id}")
        
        self.is_paid = True
        return amount


    def __add__(self, other: "Ride") -> float:
        return self.calculate_fare() + other.calculate_fare()
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Ride):
            return NotImplemented
        return self.calculate_fare() == other.calculate_fare()
    
    def __str__(self) -> str:
        return f"Ride[{self.ride_id}] for {self.rider_name} ({self._distance_km} km) - Fare: {self.calculate_fare():.2f}"

    def __repr__(self) -> str:
        return (
            f"Ride(id={self.ride_id}', rider{self.rider_name}',"
            f"distance_km={self._distance_km}, paid={self.is_paid})"
        )