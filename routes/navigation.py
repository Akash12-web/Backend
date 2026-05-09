from fastapi import APIRouter
from services.maps.directions_service import get_directions

router = APIRouter()

@router.post("/route")
def get_route(data: dict):
    places = data.get("places", [])

    if len(places) < 2:
        return {"error": "Not enough places"}

    origin = places[0]
    destination = places[-1]
    waypoints = places[1:-1]

    route = get_directions(origin, destination, waypoints)

    return {
        "route": route
    }