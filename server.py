# backend/server.py

import json
from fastapi import WebSocket, WebSocketDisconnect

# ✅ NEW STATE SYSTEM
from state import get_user_plan, update_location, update_user_plan

from services.tracking.location_manager import update_user_location
from services.tracking.deviation_detector import is_user_off_route
from ai_engine.routing.route_replanner import replan_route


async def handle_live_tracking(ws: WebSocket):
    await ws.accept()
    print("✅ WebSocket connected")

    user_id = "default"  # 🔥 later replace with real session/user id

    try:
        while True:
            data = await ws.receive_text()
            location = json.loads(data)

            print("📍 Live Location:", location)

            lat = location.get("lat")
            lng = location.get("lng")

            # ✅ Update state safely
            update_location(user_id, lat, lng)
            update_user_location(location)

            # ✅ Get current plan
            plan = get_user_plan(user_id)

            # 🔥 If no plan yet → skip
            if not plan.get("places"):
                continue

            # 🔥 Detect deviation
            off_route = is_user_off_route(
                location,
                plan["places"]
            )

            # 🔥 Replan if deviated
            if off_route:
                print("⚠️ User deviated → Replanning...")

                updated_plan = replan_route(location, plan)

                # ✅ Extract safely
                new_places = updated_plan.get("places", [])
                new_daily = updated_plan.get("daily_plan", [])

                # ✅ Save updated plan
                update_user_plan(user_id, new_places, new_daily)

                await ws.send_text(json.dumps({
                    "type": "replanned",
                    "updated_route": new_places,
                    "daily_plan": new_daily
                }))

            else:
                # ✅ Normal tracking
                await ws.send_text(json.dumps({
                    "type": "tracking",
                    "message": "on_route"
                }))

    except WebSocketDisconnect:
        print("❌ WebSocket disconnected")