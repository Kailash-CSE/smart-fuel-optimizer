# Smart Fuel Optimizer

A Django REST API that calculates driving routes and recommends cost-effective fuel stops using vehicle mileage, maximum driving range, and fuel price data.

## Features

- Accepts start and destination locations within the USA.
- Calculates driving routes using OpenStreetMap OSRM.
- Retrieves fuel prices from the provided CSV dataset.
- Identifies fuel stations near the route.
- Optimizes fuel stops to reduce estimated fuel costs.
- Enforces a maximum vehicle range of 500 miles.
- Calculates estimated fuel consumption and cost.
- Generates an interactive route map with fuel station markers.

## Technology Stack

- Python
- Django
- Django REST Framework
- Pandas
- Folium
- OpenStreetMap Nominatim
- OSRM Routing API
- CartoDB map tiles

## Installation

1. Clone the repository.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart-fuel-optimizer
```

2. Create and activate a virtual environment.

```bash
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Run database migrations.

```bash
python manage.py migrate
```

5. Start the development server.

```bash
python manage.py runserver
```

## API Usage

**Endpoint:** `POST /api/optimize-route/`

Example request:

```json
{
  "start": "Dallas, TX",
  "finish": "El Paso, TX"
}
```

The response includes route distance, estimated duration, fuel consumption, estimated fuel cost, recommended fuel stops, assumptions, and a map URL.

## Interactive Map

Open the `map_url` returned by the API in a browser to view the driving route and recommended fuel stations.

## Optimization Parameters

| Parameter | Value |
|---|---:|
| Maximum vehicle range | 500 miles |
| Vehicle mileage | 10 MPG |
| Fuel price source | Provided CSV dataset |
| Station search corridor | 25 km initially |

## Important Assumptions and Limitations

- Fuel station coordinates are approximated using US Census city centroid data because the CSV does not provide exact station coordinates.
- Fuel costs are estimates based on the provided fuel prices and assumed vehicle mileage.
- The optimizer purchases the fuel needed for each subsequent route segment.
- External geocoding and routing services require internet access.
- Public map tile and routing services may have usage limits.

## Running Tests

```bash
python manage.py test fuel_optimizer
```

