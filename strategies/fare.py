from abc import ABC, abstractmethod

class FareStrategy(ABC):
    """Contract for all ride fare calculation strategies."""

    @abstractmethod
    def calculate(self, distance_km: float) -> float:
        pass
    
class StandardFare(FareStrategy):
    def __init__(self, rate_per_km: float = 15.0):
        self.rate_per_km = rate_per_km
    
    def calculate(self, distance_km: float) -> float:
        return distance_km * self.rate_per_km


class LuxuryFare(FareStrategy):
    def __init__(self, rate_per_km: float = 20.0, luxury_fee: float = 100.0):
        self.rate_per_km = rate_per_km
        self.luxury_fee = luxury_fee
    
    def calculate(self, distance_km: float) -> float:
        return (distance_km * self.rate_per_km) + self.luxury_fee
    

class SurgeDecorator(FareStrategy):
    def __init__(self, base_strategy: FareStrategy, multiplier: float = 1.5):
        if multiplier < 1.0:
            raise ValueError("Surge multiplier cannot be less than 1.0.")
        self.base_strategy = base_strategy
        self.multiplier = multiplier
    

    def calculate(self, distance_km: float) -> float:
        return self.base_strategy.calculate(distance_km) * self.multiplier



