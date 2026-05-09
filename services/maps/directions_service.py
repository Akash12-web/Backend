# backend/services/maps/directions_service.py

import requests
from config.api_keys import GOOGLE_API_KEY


def get_directions(origin, destination, waypoints=None):
    """
    Fetch route directions from Google API
    """

    url = "https://maps.googleapis.com/maps/api/directions/json"

    params = {
        "origin": f"{origin['lat']},{origin['lng']}",
        "destination": f"{destination['lat']},{destination['lng']}",
        "key": GOOGLE_API_KEY
    }

    # 🔥 Add waypoints (for multi-stop routes)
    if waypoints:
        wp_str = "|".join(
            [f"{p['lat']},{p['lng']}" for p in waypoints]
        )
        params["waypoints"] = f"optimize:true|{wp_str}"

    try:
        res = requests.get(url, params=params)
        data = res.json()

        if data.get("status") != "OK":
            print("Directions API Error:", data)
            return {}

        route = data["routes"][0]
        leg = route["legs"][0]

        return {
            "distance": leg["distance"]["text"],
            "duration": leg["duration"]["text"],
            "polyline": route["overview_polyline"]["points"],
            "steps": leg["steps"]
        }

    except Exception as e:
        print("Directions Exception:", str(e))
        return {}