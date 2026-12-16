from django.urls import path
from .views import optimize_route_view, route_map_view

urlpatterns = [
    path("optimize-route/", optimize_route_view, name="optimize-route"),
    path("route-map/", route_map_view, name="route-map"),
]