from django.test import SimpleTestCase
from fuel_optimizer.services.fuel_optimizer import optimize_fuel_stops


class FuelOptimizerTests(SimpleTestCase):

    def setUp(self):
        self.candidates = [
            {
                "name": "Start Station",
                "route_distance_miles": 0,
                "distance_from_route_km": 1,
                "price_per_gallon": 3.00
            },
            {
                "name": "Station A",
                "route_distance_miles": 300,
                "distance_from_route_km": 1,
                "price_per_gallon": 2.80
            },
            {
                "name": "Station B",
                "route_distance_miles": 600,
                "distance_from_route_km": 1,
                "price_per_gallon": 2.70
            }
        ]

    def test_fuel_calculation(self):
        result = optimize_fuel_stops(
            route_distance_miles=800,
            candidates=self.candidates,
            max_range=500,
            mileage=10
        )

        self.assertEqual(result["total_fuel_gallons"], 80)

    def test_vehicle_range_limit(self):
        result = optimize_fuel_stops(
            route_distance_miles=800,
            candidates=self.candidates,
            max_range=500,
            mileage=10
        )

        for stop in result["fuel_stops"]:
            self.assertLessEqual(
                stop["distance_to_next_stop_miles"],
                500
            )

    def test_total_cost(self):
        result = optimize_fuel_stops(
            route_distance_miles=800,
            candidates=self.candidates,
            max_range=500,
            mileage=10
        )

        self.assertEqual(result["total_cost"], 228.0)