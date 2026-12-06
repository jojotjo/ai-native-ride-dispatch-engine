import os
from typing import Literal, Optional
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from models.ride import Ride
from strategies.fare import FareStrategy, StandardFare, LuxuryFare, SurgeDecorator
from strategies.payment import PaymentStrategy, UPIPayment, CardPayment

load_dotenv()

# --------------------------------------------------
# 1. Pydantic Output Schema (Structured Output Contract)
# --------------------------------------------------
class ParsedRideBooking(BaseModel):
    reasoning_steps: list[str] = Field(
        description="Step-by-step Chain-of-Thought breakdown extracting distance, tier, surge conditions, and payment details."
    )
    rider_name: str = Field(default="Guest Rider", description="Name of the rider if mentioned.")
    distance_km: float = Field(gt=0, description="Estimated trip distance in kilometers.")
    ride_tier: Literal["standard", "luxury"] = Field(
        default="standard",
        description="Choose 'luxury' if rider asks for premium, SUV, sedan, executive, or VIP; otherwise 'standard'."
    )
    surge_multiplier: float = Field(
        default=1.0,
        ge=1.0,
        description="Apply >1.0 (e.g., 1.5 for rain/rush hour, 2.0 for severe weather/late night) if peak conditions are mentioned."
    )
    payment_method: Literal["upi", "card"] = Field(
        default="upi",
        description="Payment preference: 'upi' (GPay, PhonePe, Paytm, UPI) or 'card' (credit/debit card)."
    )
    upi_id: str = Field(
        default="rider@upi",
        description="UPI ID if provided (e.g., 'aarav@okicici'), otherwise default to 'rider@upi'."
    )
    card_last_four: str = Field(
        default="4242",
        description="Last 4 digits of the card if provided (e.g., '8899'), otherwise default to '4242'."
    )
    fare_explanation: str = Field(
        description="Clear, polite 2-sentence explanation of how the fare will be calculated for the rider."
    )

# -----------------------------------------------
# 2. Few-Shot + Chain-of-Thought System Prompt
# -----------------------------------------------
SYSTEM_PROMPT = """
You are an AI Ride-Dispatch Parser for an enterprise fleet engine.
Analyze the rider's natural-language request using step-by-step reasoning and output structured booking parameters.

### Rules:
1. Extract `distance_km` accurately. If not explicitly stated, estimate a realistic city distance (e.g., 5.0 km for short local trips, 15.0 km for airport/cross-town).
2. Map vehicle requests: 'cab', 'auto', 'normal', 'budget' -> 'standard'. 'SUV', 'luxury', 'executive', 'business', 'premium' -> 'luxury'.
3. Detect surge triggers: normal weather/time -> 1.0. Rain/peak traffic -> 1.5. Storm/midnight/holiday -> 2.0.
4. Default payment is 'upi' unless credit/debit/card is specified. Extract `upi_id` or `card_last_four` if mentioned; otherwise use defaults ('rider@upi' / '4242').

### Few-Shot Examples:
User: "Hey, I'm Aarav. Need a quick cab for 8 km to the railway station, paying via GPay (aarav@okaxis)."
Output:
- reasoning_steps: ["Identified rider name 'Aarav'.", "Extracted explicit distance: 8.0 km.", "'quick cab' maps to standard tier.", "No weather or rush-hour triggers -> surge 1.0.", "'GPay' maps to UPI payment with ID 'aarav@okaxis'."]
- rider_name: "Aarav", distance_km: 8.0, ride_tier: "standard", surge_multiplier: 1.0, payment_method: "upi", upi_id: "aarav@okaxis", card_last_four: "4242"

User: "Book an executive SUV for a 14.5 km airport drop right now, it's pouring rain outside. Put it on my credit card ending in 9012."
Output:
- reasoning_steps: ["No rider name given -> default 'Guest Rider'.", "Extracted distance: 14.5 km.", "'executive SUV' maps to luxury tier.", "'pouring rain' triggers 1.5x weather surge.", "'credit card ending in 9012' maps to card payment ('9012')."]
- rider_name: "Guest Rider", distance_km: 14.5, ride_tier: "luxury", surge_multiplier: 1.5, payment_method: "card", upi_id: "rider@upi", card_last_four: "9012"
"""

# ----------------------------------------------
# 3. LLM Booking Parser & LLD Factory Bridge
# ----------------------------------------------
class NaturalLanguageBookingParser:
    def __init__(self, client: Optional[genai.Client] = None, model: str = "gemini-2.5-flash"):
        self.client = client or genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = model

    def parse_request(self, user_prompt: str) -> ParsedRideBooking:
        if not user_prompt or not user_prompt.strip():
            raise ValueError("Rider prompt cannot be empty.")

        response = self.client.models.generate_content(
            model=self.model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=ParsedRideBooking,
                temperature=0.1,
            ),
        )
        return response.parsed

    def build_ride_from_prompt(self, user_prompt: str) -> tuple[Ride, ParsedRideBooking]:
        """Parses NL input and wires Strategy & Decorator objects."""
        parsed = self.parse_request(user_prompt)

        # 1. Select base FareStrategy
        fare_strategy: FareStrategy = (
            LuxuryFare() if parsed.ride_tier == "luxury" else StandardFare()
        )

        # 2. Wrap with SurgeDecorator if surge > 1.0
        if parsed.surge_multiplier > 1.0:
            fare_strategy = SurgeDecorator(
                base_strategy=fare_strategy,
                multiplier=parsed.surge_multiplier,
            )

        # 3. Select PaymentStrategy with extracted payment credentials
        payment_strategy: PaymentStrategy = (
            CardPayment(parsed.card_last_four)
            if parsed.payment_method == "card"
            else UPIPayment(parsed.upi_id)
        )

        # 4. Instantiate your core Ride entity
        ride = Ride(
            rider_name=parsed.rider_name,
            distance_km=parsed.distance_km,
            fare_strategy=fare_strategy,
            payment_strategy=payment_strategy,
        )

        return ride, parsed
