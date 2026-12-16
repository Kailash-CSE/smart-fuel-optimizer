
import time
import requests
from functools import lru_cache

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URL = "https://router.project-osrm.org/route/v1/driving"

HEADERS = {
    "User-Agent": "SmartFuelOptimizer/1.0"
}


@lru_cache(maxsize=100)
def geocode_location(location):
    """Convert a US location into latitude and longitude."""

    params = {
        "q": location,
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "us",
    }

    response = requests.get(
        NOMINATIM_URL,
        params=params,
        headers=HEADERS,
        timeout=20,
    )
    response.raise_for_status()

    results = response.json()

    if not results:
        raise ValueError(f"Location not found: {location}")

    return {
        "latitude": float(results[0]["lat"]),
        "longitude": float(results[0]["lon"]),
        "display_name": results[0]["display_name"],
    }


def get_route(start, finish):
    """Find the driving route between two US locations."""

    start_location = geocode_location(start)

    # Respect Nominatim's public-service usage limit.
    time.sleep(1.1)

    finish_location = geocode_location(finish)

    start_coordinates = (
        f'{start_location["longitude"]},{start_location["latitude"]}'
    )
    finish_coordinates = (
        f'{finish_location["longitude"]},{finish_location["latitude"]}'
    )

    route_url = (
        f"{OSRM_URL}/{start_coordinates};{finish_coordinates}"
    )

    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "false",
    }

    response = requests.get(
        route_url,
        params=params,
        timeout=30,
    )
    response.raise_for_status()

    data = response.json()

    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("Unable to calculate a driving route.")

    route = data["routes"][0]

    return {
        "start": start_location,
        "finish": finish_location,
        "distance_miles": round(route["distance"] / 1609.344, 2),
        "duration_minutes": round(route["duration"] / 60, 2),
        "geometry": route["geometry"],
    }
