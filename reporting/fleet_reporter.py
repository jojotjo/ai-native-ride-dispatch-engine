from services.fleet_manager import FleetManager

class FleetReporter:
    def print_summary(self, fleet: FleetManager):
        print(f"---- {fleet.city} Fleet Rides ({len(fleet)} ---)")
        for ride in fleet.rides:
            print(f"- {ride}")
        print(f"Total Fleet Earnings: {fleet.total_earnings()}")
        print(f"Average Rated Trip: {fleet.average_rating()}")