
from math import radians, sin, cos, sqrt, atan2

from fuel_optimizer.services.fuel_data import get_fuel_stations
from fuel_optimizer.services.city_coordinates import get_city_coordinates


def distance_km(point1, point2):
    lon1, lat1 = point1
    lon2, lat2 = point2

    lat1, lat2 = radians(lat1), radians(lat2)
    dlat = lat2 - lat1
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2)
        * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * atan2(sqrt(a), sqrt(1 - a))


def get_route_samples(route_geometry, interval=20):
    coordinates = route_geometry["coordinates"]

    if not coordinates:
        raise ValueError("Route geometry has no coordinates.")

    samples = [coordinates[0]]
    travelled = 0

    for index in range(1, len(coordinates)):
        travelled += distance_km(
            coordinates[index - 1],
            coordinates[index]
        )

        if travelled >= interval:
            samples.append(coordinates[index])
            travelled = 0

    if samples[-1] != coordinates[-1]:
        samples.append(coordinates[-1])

    return samples


def get_route_cumulative_distances(coordinates):
    cumulative = [0.0]

    for index in range(1, len(coordinates)):
        segment = distance_km(
            coordinates[index - 1],
            coordinates[index]
        )
        cumulative.append(cumulative[-1] + segment)

    return cumulative

def project_station_onto_route(station_point, coordinates, cumulative):
    """
    Project a station onto the nearest route segment.
    Returns its approximate distance along the route
    and its distance from the route, both in km.
    """
    best_distance_squared = float("inf")
    best_route_distance = 0.0

    for i in range(len(coordinates) - 1):
        lon1, lat1 = coordinates[i]
        lon2, lat2 = coordinates[i + 1]

        station_lon, station_lat = station_point

        # Local equirectangular projection in kilometres
        reference_lat = radians(
            (lat1 + lat2 + station_lat) / 3
        )

        scale_x = 111.32 * cos(reference_lat)
        scale_y = 111.32

        ax = (lon1 - station_lon) * scale_x
        ay = (lat1 - station_lat) * scale_y
        bx = (lon2 - station_lon) * scale_x
        by = (lat2 - station_lat) * scale_y

        dx = bx - ax
        dy = by - ay

        denominator = dx * dx + dy * dy

        if denominator == 0:
            fraction = 0.0
        else:
            fraction = max(
                0.0,
                min(1.0, -(ax * dx + ay * dy) / denominator)
            )

        nearest_x = ax + fraction * dx
        nearest_y = ay + fraction * dy

        distance_squared = (
            nearest_x ** 2 + nearest_y ** 2
        )

        if distance_squared < best_distance_squared:
            best_distance_squared = distance_squared

            segment_length = cumulative[i + 1] - cumulative[i]

            best_route_distance = (
                cumulative[i] + fraction * segment_length
            )

    return (
        best_route_distance,
        sqrt(best_distance_squared)
    )



def find_csv_stations_near_route(
    route_geometry,
    corridor_km=25
):
    coordinates = route_geometry["coordinates"]

    route_samples = get_route_samples(route_geometry)
    cumulative = get_route_cumulative_distances(coordinates)

    csv_stations = get_fuel_stations()
    candidates = []

    for station in csv_stations:
        city_coordinates = get_city_coordinates(
            station["City"],
            station["State"]
        )

        if city_coordinates is None:
            continue

        station_point = (
            city_coordinates["longitude"],
            city_coordinates["latitude"]
        )

        nearest_distance = min(
            distance_km(station_point, point)
            for point in route_samples
        )

        if nearest_distance > corridor_km:
            continue

        # Find the nearest point on the full route.
        route_distance_km, nearest_distance = (
    project_station_onto_route(
        station_point,
        coordinates,
        cumulative
    )
)

        candidates.append({
            "opis_id": station["OPIS Truckstop ID"],
            "name": station["Truckstop Name"].strip(),
            "address": station["Address"].strip(),
            "city": station["City"].strip(),
            "state": station["State"].strip(),
            "price_per_gallon": float(station["Retail Price"]),
            "latitude": city_coordinates["latitude"],
            "longitude": city_coordinates["longitude"],
            "distance_from_route_km": round(nearest_distance, 2),
"route_distance_miles": round(
    route_distance_km * 0.621371, 2
),
"location_is_approximate": True,
        })

    return candidates
