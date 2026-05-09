from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import time

from ai_engine.main_pipeline import run_pipeline

from services.transport.transport_service import (
    generate_transport_data
)
from ai_engine.pricing.entry_fee_service import (
    get_entry_fee
)

from state import update_user_plan

router = APIRouter()

########################################################
# 🚀 RATE LIMIT
########################################################

LAST_CALL_TIME = 0
COOLDOWN = 2


########################################################
# 🚀 REQUEST MODEL
########################################################

class AIRequest(BaseModel):

    location: str

    interests: List[str]

    budget: int

    days: int

    transport_mode: str

    user_lat: Optional[float] = None

    user_lng: Optional[float] = None


########################################################
# 🚀 MAIN ROUTE
########################################################

@router.post("/try-ai")
def generate_ai_plan(user_input: AIRequest):

    global LAST_CALL_TIME

    try:

        ################################################
        # 🚀 RATE LIMIT
        ################################################
        now = time.time()

        if now - LAST_CALL_TIME < COOLDOWN:

            return {
                "status": "error",
                "message": "Too many requests"
            }

        LAST_CALL_TIME = now

        ################################################
        # 🚀 INPUT DATA
        ################################################
        data = user_input.dict()

        ################################################
        # ✅ INTERESTS NORMALIZE
        ################################################
        if isinstance(data["interests"], str):

            data["interests"] = [

                i.strip()

                for i in data["interests"].split(",")

                if i.strip()
            ]

        ################################################
        # ✅ BUDGET NORMALIZE
        ################################################
        try:

            data["budget"] = int(data["budget"])

        except:

            data["budget"] = 5000

        ################################################
        # ✅ MINIMUM BUDGET
        ################################################
        if data["budget"] < 5000:

            data["budget"] = 5000

        ################################################
        # ✅ DAYS
        ################################################
        if data["days"] <= 0:

            data["days"] = 3

        ################################################
        # ✅ TRANSPORT MODE
        ################################################
        valid_modes = ["car", "bus", "train"]

        mode = str(
            data.get("transport_mode", "car")
        ).lower()

        if mode not in valid_modes:

            mode = "car"

        data["transport_mode"] = mode

        print("🔥 AI INPUT:", data)

        ################################################
        # 🚀 RUN PIPELINE
        ################################################
        result = run_pipeline(data)

        ################################################
        # 🚀 EXTRACT
        ################################################
        places = result.get("places", [])

        daily_plan = result.get("daily_plan", [])

        ################################################
        # 🚀 CLEAN PLACES
        ################################################
        

        cleaned_places = []

        seen = set()

        for place in places:

            if not isinstance(place, dict):
                continue

            place_name = place.get("name")

            lat = place.get("lat")

            lng = place.get("lng")

    ################################################
    # 🔴 VALIDATION
    ################################################
            if not place_name:
                continue

            if lat is None or lng is None:
                continue

    ################################################
    # 🔴 REMOVE DUPLICATES
    ################################################
            key = place_name.lower().strip()

            if key in seen:
                continue

            seen.add(key)

    ################################################
    # 💰 ENTRY FEE
    ################################################
            entry_fee = get_entry_fee(
        place_name
    )

    ################################################
    # ✅ FINAL PLACE
    ################################################
            cleaned_places.append({

        "name": place_name,

        "lat": lat,

        "lng": lng,

        "description": place.get(

            "description",

            "Beautiful tourist place."
        ),

        "entry_fee": entry_fee
    })
            

########################################################
# 🚀 CLEAN DAILY PLAN
########################################################
        cleaned_plan = []

        for day in daily_plan:

            if not isinstance(day, dict):
                continue

            places = day.get("places", [])

            day_places = []

            for place in places:

                if not isinstance(place, dict):
                    continue

                day_places.append({

                "name": place.get("name"),

                "lat": place.get("lat"),

                "lng": place.get("lng"),

                "description": place.get(
                "description",
                "Tourist place"
            ),

            "entry_fee": place.get(
                "entry_fee",
                "Free"
            )
        })

        cleaned_plan.append({

        "places": day_places,

        "hotel": day.get("hotel", {}),

        "food": day.get("food", {}),

        "local_transport": day.get(
            "local_transport",
            {}
        )
    })
                
                
                
################################################
# 📅 AUTO CREATE DAILY PLAN
################################################

        if not daily_plan:

            daily_plan = []

            places_per_day = max(

        1,

        len(cleaned_places) // data["days"]
    )

            for i in range(data["days"]):

                start = i * places_per_day

                end = start + places_per_day

                day_places = cleaned_places[start:end]

                if day_places:

                    daily_plan.append(day_places)

        ################################################
        # 🚀 TRANSPORT INFO
        ################################################
        transport_info = []

        ################################################
        # ONLY IF USER LOCATION EXISTS
        ################################################
        if (
            data.get("user_lat") is not None
            and
            data.get("user_lng") is not None
        ):

            transport_info = generate_transport_data(

                user_location={

                    "lat": data["user_lat"],
                    "lng": data["user_lng"]
                },

                destination=data["location"],

                places=cleaned_places[:5],

                mode=data["transport_mode"]
            )

        ################################################
        # 🚀 SAVE STATE
        ################################################
        try:

            update_user_plan(

                "default",

                cleaned_places,

                cleaned_plan
            )

        except Exception as e:

            print("⚠️ State Save Error:", str(e))

        ################################################
        # ✅ FINAL RESPONSE
        ################################################
        return {

            "status": "success",

            "itinerary":
                result.get(
                    "itinerary",
                    "No itinerary"
                ),

            "places":
                cleaned_places,

            "daily_plan":
                cleaned_plan,

            ################################################
            # ✅ NEW TRANSPORT DATA
            ################################################
            "travel_info":
                transport_info,

            "transport_mode":
                data["transport_mode"],

            "budget":
                data["budget"],

            "total_places":
                len(cleaned_places),

            "total_days":
                len(cleaned_plan)
        }

    ####################################################
    # 🔴 GLOBAL ERROR
    ####################################################
    except Exception as e:

        print("❌ AI ROUTE ERROR:", str(e))

        raise HTTPException(

            status_code=500,

            detail="AI pipeline failed"
        )