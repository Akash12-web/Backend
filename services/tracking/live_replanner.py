# backend/services/tracking/live_replanner.py

from ai_engine.routing.route_optimizer import optimize_route
from ai_engine.utils.helpers import split_by_days


def replan_from_current_location(user_location, current_plan):
    """
    Rebuild route starting from user's current location
    """

    places = current_plan.get("places", [])
    days = len(current_plan.get("daily_plan", [])) or 1

    if not places:
        return current_plan

    # 🔥 Remove already visited places (simple heuristic)
    remaining_places = filter_remaining_places(user_location, places)

    if not remaining_places:
        return current_plan

    # 🔥 Add current location as starting point
    updated_places = [{
        "name": "Current Location",
        "lat": user_location["lat"],
        "lng": user_location["lng"]
    }] + remaining_places

    # 🔥 Optimize route again
    optimized = optimize_route(updated_places)

    # 🔥 Split again by days
    new_daily_plan = split_by_days(optimized, days)

    return {
        "places": optimized,
        "daily_plan": new_daily_plan
    }


##########################################################

def filter_remaining_places(user_loc, places, threshold_km=0.5):
    """
    Remove places already visited (very close to user)
    """

    from services.tracking.deviation_detector import calculate_distance

    remaining = []

    for place in places:
        dist = calculate_distance(
            (user_loc["lat"], user_loc["lng"]),
            (place["lat"], place["lng"])
        )

        # 🔥 Keep only far places (not visited)
        if dist > threshold_km:
            remaining.append(place)

    return remaining