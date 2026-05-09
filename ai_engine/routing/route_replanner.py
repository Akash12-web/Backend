from ai_engine.utils.geo_utils import is_user_off_route
from ai_engine.routing.route_optimizer import optimize_route


def replan_route(user_location, current_plan):
    places = current_plan.get("places", [])

    if not places:
        return {"updated_route": []}

    # 🔥 Check deviation
    if not is_user_off_route(user_location, places):
        return {"updated_route": places}

    print("⚠️ User deviated → Replanning...")

    # 🔥 Re-optimize from current location
    new_places = sorted(
        places,
        key=lambda p: (
            (p["lat"] - user_location["lat"])**2 +
            (p["lng"] - user_location["lng"])**2
        )
    )

    optimized = optimize_route(new_places)

    return {"updated_route": optimized}