from unittest.mock import MagicMock
import pytest

from ai.prompts import NaturalLanguageBookingParser, ParsedRideBooking
from strategies.fare import LuxuryFare, StandardFare, SurgeDecorator
from strategies.payment import CardPayment, UPIPayment


@pytest.fixture
def mock_genai_client():
    return MagicMock()


def test_build_standard_upi_ride(mock_genai_client):
    fake_parsed = ParsedRideBooking(
        reasoning_steps=["Standard 10km ride", "UPI payment"],
        rider_name="Aarav",
        distance_km=10.0,
        ride_tier="standard",
        surge_multiplier=1.0,
        payment_method="upi",
        upi_id="aarav@upi",
        fare_explanation="10 km at 15/km = 150.00.",
    )
    mock_genai_client.models.generate_content.return_value.parsed = fake_parsed

    parser = NaturalLanguageBookingParser(client=mock_genai_client)
    ride, details = parser.build_ride_from_prompt("Standard ride for Aarav, 10 km via UPI")

    assert ride.rider_name == "Aarav"
    assert ride.distance_km == 10.0
    assert isinstance(ride.fare_strategy, StandardFare)
    assert isinstance(ride.payment_strategy, UPIPayment)
    assert ride.payment_strategy.upi_id == "aarav@upi"
    assert ride.calculate_fare() == 150.0
    assert len(ride.ride_id) == 8


def test_build_luxury_surge_card_ride(mock_genai_client):
    fake_parsed = ParsedRideBooking(
        reasoning_steps=["Luxury SUV", "1.5x rain surge", "Card payment"],
        rider_name="Simran",
        distance_km=10.0,
        ride_tier="luxury",
        surge_multiplier=1.5,
        payment_method="card",
        card_last_four="9876",
        fare_explanation="((10 * 20) + 100) * 1.5 = 450.00.",
    )
    mock_genai_client.models.generate_content.return_value.parsed = fake_parsed

    parser = NaturalLanguageBookingParser(client=mock_genai_client)
    ride, _ = parser.build_ride_from_prompt("Luxury SUV for Simran, 10km in rain, pay by card 9876")

    assert isinstance(ride.fare_strategy, SurgeDecorator)
    assert isinstance(ride.fare_strategy.base_strategy, LuxuryFare)
    assert isinstance(ride.payment_strategy, CardPayment)
    assert ride.payment_strategy.card_last_four == "9876"
    assert ride.calculate_fare() == 450.0


def test_empty_prompt_raises_value_error(mock_genai_client):
    parser = NaturalLanguageBookingParser(client=mock_genai_client)
    with pytest.raises(ValueError, match="Rider prompt cannot be empty"):
        parser.build_ride_from_prompt("   ")
