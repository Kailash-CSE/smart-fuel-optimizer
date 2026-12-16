
import csv
import re
from pathlib import Path
from functools import lru_cache

from django.conf import settings


GAZETTEER_PATH = (
    Path(settings.BASE_DIR)
    / "data"
    / "us_places"
    / "2025_Gaz_place_national.txt"
)


def normalize_city(name):
    """Normalize city names for matching."""

    name = name.strip().upper()

    name = re.sub(
        r"\s+(CITY|TOWN|CDP|VILLAGE|BOROUGH|MUNICIPALITY)$",
        "",
        name,
    )

    return re.sub(r"[^A-Z0-9]", "", name)


@lru_cache(maxsize=1)
def load_city_coordinates():
    """Load US city/place coordinates from the Census Gazetteer."""

    if not GAZETTEER_PATH.exists():
        raise FileNotFoundError(
            f"Gazetteer file not found: {GAZETTEER_PATH}"
        )

    locations = {}

    with open(
        GAZETTEER_PATH,
        "r",
        encoding="utf-8",
        newline="",
    ) as file:

        reader = csv.DictReader(file, delimiter="|")

        for row in reader:
            state = row["USPS"].strip().upper()
            city = normalize_city(row["NAME"])

            if not city or not state:
                continue

            key = (city, state)

            locations.setdefault(key, []).append({
                "latitude": float(row["INTPTLAT"]),
                "longitude": float(row["INTPTLONG"]),
                "gazetteer_name": row["NAME"],
            })

    return locations


def get_city_coordinates(city, state):
    """Return approximate coordinates for a city and state."""

    locations = load_city_coordinates()

    key = (normalize_city(city), state.strip().upper())

    matches = locations.get(key, [])

    if not matches:
        return None

    # If multiple places share a name, use the first Gazetteer entry.
    result = matches[0].copy()

    result["is_approximate"] = True

    return result
