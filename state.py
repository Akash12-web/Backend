# backend/state.py

from threading import Lock
import time

# 🔒 Thread safety
lock = Lock()

# 🌍 Multi-user state (key = session/user_id)
USER_PLANS = {}

def get_user_plan(user_id: str = "default"):
    with lock:
        if user_id not in USER_PLANS:
            USER_PLANS[user_id] = {
                "places": [],
                "daily_plan": [],
                "last_location": None,
                "last_updated": None,
                "status": "idle"
            }
        return USER_PLANS[user_id]


def update_user_plan(user_id: str, places, daily_plan):
    with lock:
        USER_PLANS[user_id] = {
            "places": places,
            "daily_plan": daily_plan,
            "last_location": None,
            "last_updated": time.time(),
            "status": "updated"
        }


def update_location(user_id: str, lat: float, lng: float):
    with lock:
        plan = get_user_plan(user_id)
        plan["last_location"] = {"lat": lat, "lng": lng}
        plan["status"] = "tracking"


def reset_user_plan(user_id: str):
    with lock:
        USER_PLANS[user_id] = {
            "places": [],
            "daily_plan": [],
            "last_location": None,
            "last_updated": None,
            "status": "reset"
        }