
import pandas as pd
from pathlib import Path
from functools import lru_cache
from django.conf import settings


# CSV file location
CSV_PATH = (
    Path(settings.BASE_DIR)
    / "data"
    / "fuel-prices-for-be-assessment.csv"
)

# Expected columns from the company dataset
REQUIRED_COLUMNS = [
    "OPIS Truckstop ID",
    "Truckstop Name",
    "Address",
    "City",
    "State",
    "Retail Price",
]


@lru_cache(maxsize=1)
def load_fuel_data():
    """
    Load fuel station data once and reuse it.
    """

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Fuel dataset not found: {CSV_PATH}"
        )

    df = pd.read_csv(CSV_PATH)

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Convert fuel prices to numeric values
    df["Retail Price"] = pd.to_numeric(
        df["Retail Price"],
        errors="coerce"
    )

    # Remove invalid fuel prices
    df = df.dropna(subset=["Retail Price"])

    # Remove zero or negative prices
    df = df[df["Retail Price"] > 0]

    # Convert records into Python dictionaries
    stations = df.to_dict(orient="records")

    return stations


def get_fuel_stations():
    """
    Return all available fuel stations.
    """

    return load_fuel_data()


def get_station_count():
    """
    Return total number of valid fuel stations.
    """

    return len(load_fuel_data())

