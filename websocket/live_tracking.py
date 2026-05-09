import json
import time
from fastapi import WebSocket, WebSocketDisconnect

from state import CURRENT_PLAN
from services.tracking.location_manager import update_user_location
from ai_engine.main_pipeline import replan_route

# 🔥 CONFIG (TUNE THIS)
DEVIATION_THRESHOLD = 0.01   # ~1 km
REPLAN_COOLDOWN = 5          # seconds

last_replan_time = 0


def is_deviated(user_loc, next_place):
    """
    Check if user deviated significantly from next planned place
    """
    if not next_place:
        return False

    lat_diff = abs(user_loc["lat"] - next_place["lat"])
    lng_diff = abs(user_loc["lng"] - next_place["lng"])

    return lat_diff > DEVIATION_THRESHOLD or lng_diff > DEVIATION_THRESHOLD


async def handle_live_tracking(ws: WebSocket):
    global last_replan_time

    await ws.accept()
    print("✅ WebSocket Connected")

    try:
        while True:
            data = await ws.receive_text()
            location = json.loads(data)

            # 🔥 Update live location
            update_user_location(location)
            print("📍 Live Location:", location)

            places = CURRENT_PLAN.get("places", [])

            if not places:
                continue

            next_place = places[0]

            # 🚨 Check deviation
            deviated = is_deviated(location, next_place)

            # ⏱️ Cooldown check
            current_time = time.time()
            can_replan = (current_time - last_replan_time) > REPLAN_COOLDOWN

            if deviated and can_replan:
                print("⚠️ User deviated → Replanning...")

                try:
                    # 🔥 Call AI replanning
                    updated = replan_route(location, CURRENT_PLAN)

                    last_replan_time = current_time

                    # ✅ Send only updated route
                    await ws.send_text(json.dumps({
                        "status": "replanned",
                        "updated_route": updated.get("places", [])
                    }))

                except Exception as e:
                    print("❌ Replanning Error:", str(e))

            else:
                # ✅ Optional: send heartbeat / no change
                await ws.send_text(json.dumps({
                    "status": "no_change"
                }))

    except WebSocketDisconnect:
        print("❌ WebSocket Disconnected")

    except Exception as e:
        print("❌ WebSocket Error:", str(e))