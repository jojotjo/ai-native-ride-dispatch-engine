class FleetError(Exception):
    """Base exception for all ride-sharing domain errors."""


class InvalidRatingError(FleetError):
    """Raised when a rider rating falls outside the valid 1 to 5 range."""


class InvalidRideDataError(FleetError):
    """Raised when ride parameters (such as distance) are invalid."""


class PaymentFailedError(FleetError):
    """Raised when a payment gateway fails or rejects a charge."""
