# backend/services/tracking/location_manager.py

from state import get_user_plan, update_location


def update_user_location(location: dict, user_id: str = "default"):
    """
    Update user's latest location in state
    """
    if not location:
        return

    lat = location.get("lat")
    lng = location.get("lng")

    if lat is None or lng is None:
        return

    # ✅ Safe update
    update_location(user_id, lat, lng)


def get_user_location(user_id: str = "default"):
    """
    Get last known user location
    """
    plan = get_user_plan(user_id)

    return plan.get("last_location")