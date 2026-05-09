# backend/services/maps/distance_matrix.py

import requests
from config.api_keys import GOOGLE_API_KEY


def get_distance_matrix(origins, destinations):
    """
    Get travel time + distance between multiple points
    """

    url = "https://maps.googleapis.com/maps/api/distancematrix/json"

    origins_str = "|".join(
        [f"{o['lat']},{o['lng']}" for o in origins]
    )

    destinations_str = "|".join(
        [f"{d['lat']},{d['lng']}" for d in destinations]
    )

    params = {
        "origins": origins_str,
        "destinations": destinations_str,
        "mode": "driving",
        "key": GOOGLE_API_KEY
    }

    try:
        res = requests.get(url, params=params)
        data = res.json()

        if data.get("status") != "OK":
            print("Distance Matrix Error:", data)
            return []

        results = []

        for row in data["rows"]:
            for element in row["elements"]:
                results.append({
                    "distance": element.get("distance", {}).get("text"),
                    "duration": element.get("duration", {}).get("text"),
                    "duration_value": element.get("duration", {}).get("value")
                })

        return results

    except Exception as e:
        print("Distance Matrix Exception:", str(e))
        return []