
from django.shortcuts import render
from django.http import HttpResponse
# Create your views here.

import folium

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from fuel_optimizer.services.route_service import get_route
from fuel_optimizer.services.fuel_matching import find_csv_stations_near_route
from fuel_optimizer.services.fuel_optimizer import optimize_fuel_stops


@api_view(["POST"])
def optimize_route_view(request):
    start = request.data.get("start")
    finish = request.data.get("finish")

    if not start or not finish:
        return Response(
            {"error": "Both start and finish locations are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # 1. Calculate the driving route
        route = get_route(start, finish)

        # 2. Find fuel stations near the route
        candidates = find_csv_stations_near_route(
            route["geometry"]
        )

        # 3. Optimize fuel stops
        result = optimize_fuel_stops(
            route_distance_miles=route["distance_miles"],
            candidates=candidates,
            max_range=500,
            mileage=10
        )

        # 4. Generate a map
        coordinates = route["geometry"]["coordinates"]
        map_center = [
            route["start"]["latitude"],
            route["start"]["longitude"]
        ]

        fuel_map = folium.Map(
    location=map_center,
    zoom_start=6,
    tiles="CartoDB positron"
)

        route_points = [
            [latitude, longitude]
            for longitude, latitude in coordinates
        ]

        folium.PolyLine(
            route_points,
            color="blue",
            weight=5,
            tooltip="Driving Route"
        ).add_to(fuel_map)

        for stop in result["fuel_stops"]:
            station = stop["station"]

            folium.Marker(
                location=[
                    station["latitude"],
                    station["longitude"]
                ],
                popup=(
                    f'{station["name"]}<br>'
                    f'{station["city"]}, {station["state"]}<br>'
                    f'Price: ${stop["price_per_gallon"]}'
                ),
                tooltip=station["name"],
                icon=folium.Icon(color="green")
            ).add_to(fuel_map)

        map_html = fuel_map._repr_html_()

        # 5. Return API response
        return Response({
            "start": start,
            "finish": finish,
            "distance_miles": route["distance_miles"],
            "duration_minutes": route["duration_minutes"],
            "total_fuel_gallons": result["total_fuel_gallons"],
            "total_fuel_cost": result["total_cost"],
            "fuel_stops": [
                {
                    "name": stop["station"]["name"],
                    "city": stop["station"]["city"],
                    "state": stop["station"]["state"],
                    "price_per_gallon": stop["price_per_gallon"],
                    "fuel_needed_gallons": stop["fuel_needed_gallons"],
                    "distance_to_next_stop_miles": stop["distance_to_next_stop_miles"],
                    "segment_cost": stop["segment_cost"],
                    "location_is_approximate": True
                }
                for stop in result["fuel_stops"]
            ],
            "map_url": request.build_absolute_uri(
    "/api/route-map/?start="
    + start.replace(" ", "%20")
    + "&finish="
    + finish.replace(" ", "%20")
),
            "assumptions": result["assumptions"]
        })

    except ValueError as error:
        return Response(
            {"error": str(error)},
            status=status.HTTP_400_BAD_REQUEST
        )

    except Exception as error:
        return Response(
            {"error": f"Unable to optimize route: {str(error)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

def route_map_view(request):
    start = request.GET.get("start")
    finish = request.GET.get("finish")

    if not start or not finish:
        return HttpResponse(
            "Please provide start and finish locations.",
            status=400
        )

    try:
        route = get_route(start, finish)
        candidates = find_csv_stations_near_route(route["geometry"])

        result = optimize_fuel_stops(
            route_distance_miles=route["distance_miles"],
            candidates=candidates,
            max_range=500,
            mileage=10
        )

        coordinates = route["geometry"]["coordinates"]
        map_center = [
            route["start"]["latitude"],
            route["start"]["longitude"]
        ]

        fuel_map = folium.Map(
    location=map_center,
    zoom_start=6,
    tiles="CartoDB positron"
)

        route_points = [
            [latitude, longitude]
            for longitude, latitude in coordinates
        ]

        folium.PolyLine(
            route_points,
            color="blue",
            weight=5,
            tooltip="Driving Route"
        ).add_to(fuel_map)

        for stop in result["fuel_stops"]:
            station = stop["station"]
            folium.Marker(
                location=[station["latitude"], station["longitude"]],
                popup=(
                    f'{station["name"]}<br>'
                    f'{station["city"]}, {station["state"]}<br>'
                    f'Price: ${stop["price_per_gallon"]}'
                ),
                tooltip=station["name"],
                icon=folium.Icon(color="green")
            ).add_to(fuel_map)

        return HttpResponse(fuel_map.get_root().render())

    except ValueError as error:
        return HttpResponse(str(error), status=400)
    except Exception:
        return HttpResponse(
            "Unable to generate route map.",
            status=500
        )    
