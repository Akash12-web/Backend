# ai_engine/utils/geo_utils.py

import math


# 🌍 HAVERSINE DISTANCE (km)
def calculate_distance(a, b):
    R = 6371  # Earth radius (km)

    dlat = math.radians(b[0] - a[0])
    dlon = math.radians(b[1] - a[1])

    x = (
        math.sin(dlat / 2) ** 2 +
        math.cos(math.radians(a[0])) *
        math.cos(math.radians(b[0])) *
        math.sin(dlon / 2) ** 2
    )

    return 2 * R * math.atan2(math.sqrt(x), math.sqrt(1 - x))


# 🚗 ETA CALCULATION
def calculate_eta(user_loc, destination, speed_kmph=40):
    """
    Estimate ETA based on avg speed
    """

    dist = calculate_distance(
        (user_loc["lat"], user_loc["lng"]),
        (destination["lat"], destination["lng"])
    )

    eta_hours = dist / speed_kmph if speed_kmph > 0 else 0

    return {
        "distance_km": round(dist, 2),
        "eta_minutes": round(eta_hours * 60)
    }


# 🧭 DISTANCE TO ROUTE (IMPORTANT)
def distance_to_route(user_loc, places):
    """
    Find minimum distance from user to any route point
    """

    user = (user_loc["lat"], user_loc["lng"])

    distances = [
        calculate_distance(user, (p["lat"], p["lng"]))
        for p in places
    ]

    return min(distances) if distances else float("inf")


# 🚨 SMART DEVIATION DETECTOR (Uber-level)
def is_user_off_route(user_loc, places, threshold_km=3):
    """
    Detect if user deviated from planned route
    """

    if not places:
        return False

    # 🔥 Distance to nearest route point (NOT just next place)
    min_dist = distance_to_route(user_loc, places)

    print(f"📏 Min distance to route: {round(min_dist, 2)} km")

    return min_dist > threshold_km


# 🔥 NEXT PLACE FINDER (SMART)
def get_next_closest_place(user_loc, places):
    """
    Dynamically find nearest place instead of fixed order
    """

    if not places:
        return None

    user = (user_loc["lat"], user_loc["lng"])

    closest = min(
        places,
        key=lambda p: calculate_distance(user, (p["lat"], p["lng"]))
    )

    return closest


# 🚀 ROUTE PROGRESS TRACKER
def get_route_progress(user_loc, places):
    """
    Returns progress % based on visited distance
    """

    if not places:
        return 0

    user = (user_loc["lat"], user_loc["lng"])

    total = 0
    covered = 0

    for i in range(len(places) - 1):
        a = (places[i]["lat"], places[i]["lng"])
        b = (places[i + 1]["lat"], places[i + 1]["lng"])

        segment = calculate_distance(a, b)
        total += segment

        # if user passed this segment (rough logic)
        if calculate_distance(user, b) < 1:
            covered += segment

    progress = (covered / total) * 100 if total > 0 else 0

    return round(progress, 1)