# ==============================================================================
# CAPSTONE PROJECT: Ride-Sharing Fleet & Fare Manager
# ==============================================================================

import asyncio
import time

from exceptions import FleetError
from models.ride import Ride
from models.wallet import FleetWallet
from reporting.fleet_reporter import FleetReporter
from services.fleet_manager import FleetManager
from services.gps_tracker import broadcast_live_etas
from services.notification_service import NotificationService
from services.route_optimizer import run_route_optimization
from strategies.fare import LuxuryFare, StandardFare
from strategies.notification import SMSNotifier
from services.payment_processor import PaymentProcessor
from strategies.payment import CardPayment, UPIPayment



if __name__ == "__main__":
    wallet = FleetWallet()
    my_fleet = FleetManager("Chandigarh")
    notifier_service = NotificationService(SMSNotifier())
    payment_service = PaymentProcessor(wallet)

    # Create rides using Strategy Composition (FareStrategy + PaymentStrategy)
    acc1 = Ride("Aarav", 10, StandardFare(15), UPIPayment("aarav@upi"))
    acc2 = Ride("Diya", 12, LuxuryFare(20, 100), CardPayment("4242"))
    acc3 = Ride("Kabir", 5, StandardFare(15), UPIPayment("kabir@upi"))

    my_fleet.add_ride(acc1)
    my_fleet.add_ride(acc2)
    my_fleet.add_ride(acc3)

    start = time.time()
    notifier_service.notify_riders(my_fleet.rides)
    print(f"All notifications completed in {time.time() - start:.2f} seconds")

    for ride , rating in [(acc1, 5), (acc2, 7), (acc3, 4)]:
        try:
            ride.set_rating(rating)
        except FleetError as e:
            print(f"Handled rating error: {e}")

    
    reporter = FleetReporter()
    reporter.print_summary(my_fleet)

    print(f"Total Rides in Fleet: {len(my_fleet)}")
    print(f"Combined Fare (Aarav + Diya): ₹{acc1 + acc2}")
    print(f"Are Aarav and Kabir fares equal? {acc1 == acc3}")
    print(my_fleet.rides) 

    payment_service.process_rides(my_fleet.rides)
    print(f"Thread-Safe Wallet Balance: ₹{wallet.balance}")

    start_cpu = time.time()
    run_route_optimization(my_fleet.rides)
    print(f"CPU route optimization completed in {time.time() - start_cpu:.2f} seconds")

    start_async = time.time()
    asyncio.run(broadcast_live_etas(my_fleet.rides))
    print(f"Async ETA broadcast completed in {time.time() - start_async:.2f} seconds")






