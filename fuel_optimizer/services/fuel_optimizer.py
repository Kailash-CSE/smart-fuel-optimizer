
def optimize_fuel_stops(
    route_distance_miles,
    candidates,
    max_range=500,
    mileage=10,
    max_offset_km=10,
):
    """
    Find the minimum-cost sequence of fuel stations.

    Assumption:
    Fuel is purchased at the beginning of each route segment,
    in the exact quantity required to reach the next stop.
    """

    if route_distance_miles <= 0:
        raise ValueError("Route distance must be positive.")

    if max_range <= 0 or mileage <= 0:
        raise ValueError("Range and mileage must be positive.")

    # Select candidates whose approximate city-centroid
    # position is sufficiently close to the route.
    valid = [
        station.copy()
        for station in candidates
        if station["distance_from_route_km"] <= max_offset_km
        and 0 < station["route_distance_miles"] < route_distance_miles
    ]

    # Group stations at the same approximate position.
    # Keep the cheapest station for each position.
    grouped = {}

    for station in valid:
        position = round(station["route_distance_miles"], 1)

        if (
            position not in grouped
            or station["price_per_gallon"]
            < grouped[position]["price_per_gallon"]
        ):
            grouped[position] = station

    stations = sorted(
        grouped.values(),
        key=lambda s: s["route_distance_miles"]
    )

    # Find the cheapest station near the route origin.
    origin_candidates = [
        s for s in candidates
        if s["route_distance_miles"] <= 25
        and s["distance_from_route_km"] <= max_offset_km
    ]

    if not origin_candidates:
        raise ValueError("No suitable starting fuel station found.")

    origin = min(
        origin_candidates,
        key=lambda s: s["price_per_gallon"]
    )

    # The origin is a virtual starting point at mile zero.
    nodes = [{
        "route_distance_miles": 0.0,
        "price_per_gallon": origin["price_per_gallon"],
        "station": origin,
        "is_origin": True,
    }]

    for station in stations:
        if station["route_distance_miles"] > 1:
            nodes.append({
                "route_distance_miles": station["route_distance_miles"],
                "price_per_gallon": station["price_per_gallon"],
                "station": station,
                "is_origin": False,
            })

    # Destination has no fuel purchase price.
    nodes.append({
        "route_distance_miles": route_distance_miles,
        "price_per_gallon": None,
        "station": None,
        "is_destination": True,
    })

    nodes.sort(key=lambda n: n["route_distance_miles"])

    count = len(nodes)
    costs = [float("inf")] * count
    previous = [None] * count

    costs[0] = 0.0

    # Dynamic programming:
    # Try every reachable next station.
    for i in range(count - 1):
        if costs[i] == float("inf"):
            continue

        for j in range(i + 1, count):
            distance = (
                nodes[j]["route_distance_miles"]
                - nodes[i]["route_distance_miles"]
            )

            if distance <= 0:
                continue

            if distance > max_range:
                break

            fuel_needed = distance / mileage

            segment_cost = (
                fuel_needed * nodes[i]["price_per_gallon"]
            )

            new_cost = costs[i] + segment_cost

            if new_cost < costs[j]:
                costs[j] = new_cost
                previous[j] = i

    destination_index = count - 1

    if costs[destination_index] == float("inf"):
        raise ValueError(
            "No feasible fuel-stop sequence found."
        )

    # Reconstruct the optimal route.
    selected = []
    current = destination_index

    while current is not None:
        selected.append(nodes[current])
        current = previous[current]

    selected.reverse()

    stops = []

    for index in range(len(selected) - 1):
        current_node = selected[index]
        next_node = selected[index + 1]

        distance = (
            next_node["route_distance_miles"]
            - current_node["route_distance_miles"]
        )

        fuel = distance / mileage
        price = current_node["price_per_gallon"]

        stops.append({
            "station": current_node["station"],
            "distance_to_next_stop_miles": round(distance, 2),
            "fuel_needed_gallons": round(fuel, 2),
            "price_per_gallon": round(price, 3),
            "segment_cost": round(fuel * price, 2),
        })

    return {
        "total_cost": round(costs[destination_index], 2),
        "total_fuel_gallons": round(
            route_distance_miles / mileage, 2
        ),
        "total_distance_miles": round(route_distance_miles, 2),
        "fuel_stops": stops,
        "assumptions": {
            "max_range_miles": max_range,
            "mileage_mpg": mileage,
            "max_offset_km": max_offset_km,
            "starting_fuel": "Purchased at origin-area station",
            "station_coordinates": "Approximate city centroids",
        },
    }
