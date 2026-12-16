
import requests
from math import radians, sin, cos, sqrt, atan2

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "SmartFuelOptimizer/1.0"
}


def haversine_km(point1, point2):
    lon1, lat1 = point1
    lon2, lat2 = point2

    lat1, lat2 = radians(lat1), radians(lat2)
    dlat = lat2 - lat1
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * atan2(sqrt(a), sqrt(1 - a))


def sample_route_coordinates(coordinates, interval_km=10):
    if not coordinates:
        raise ValueError("Route geometry has no coordinates.")

    sampled = [coordinates[0]]
    distance_since_sample = 0

    for index in range(1, len(coordinates)):
        distance_since_sample += haversine_km(
            coordinates[index - 1],
            coordinates[index],
        )

        if distance_since_sample >= interval_km:
            sampled.append(coordinates[index])
            distance_since_sample = 0

    if sampled[-1] != coordinates[-1]:
        sampled.append(coordinates[-1])

    return sampled


def find_fuel_stations(route_geometry, radius_m=5000):
    coordinates = route_geometry["coordinates"]
    sampled = sample_route_coordinates(coordinates)

    filters = []

    for longitude, latitude in sampled:
        filters.append(
            f'nwr(around:{radius_m},{latitude},{longitude})'
            '[amenity=fuel];'
        )

    query = f"""
    [out:json][timeout:60];
    (
        {"".join(filters)}
    );
    out center;
    """

    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers=HEADERS,
        timeout=90,
    )
    response.raise_for_status()

    elements = response.json().get("elements", [])

    stations = []

    for element in elements:
        tags = element.get("tags", {})

        if element["type"] == "node":
            latitude = element.get("lat")
            longitude = element.get("lon")
        else:
            center = element.get("center", {})
            latitude = center.get("lat")
            longitude = center.get("lon")

        if latitude is None or longitude is None:
            continue

        stations.append({
            "osm_id": element["id"],
            "name": tags.get("name", "Unknown station"),
            "latitude": latitude,
            "longitude": longitude,
            "brand": tags.get("brand"),
            "tags": tags,
        })

    return stations
