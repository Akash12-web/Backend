# backend/services/tracking/deviation_detector.py

import math


# 🔥 Haversine formula (distance in KM)
def calculate_distance(a, b):
    R = 6371  # Earth radius (km)

    dlat = math.radians(b[0] - a[0])
    dlon = math.radians(b[1] - a[1])

    x = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(a[0]))
        * math.cos(math.radians(b[0]))
        * math.sin(dlon / 2) ** 2
    )

    return 2 * R * math.atan2(math.sqrt(x), math.sqrt(1 - x))


def is_user_off_route(user_loc, planned_places, threshold_km=2.0):
    """
    Check if user is far from next planned destination
    """

    if not user_loc or not planned_places:
        return False

    # 🔥 Next destination (first place)
    next_place = planned_places[0]

    user_coords = (user_loc["lat"], user_loc["lng"])
    place_coords = (next_place["lat"], next_place["lng"])

    distance = calculate_distance(user_coords, place_coords)

    print(f"📏 Distance from next place: {distance:.2f} km")

    return distance > threshold_km