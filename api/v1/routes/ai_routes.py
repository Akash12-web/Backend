from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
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

    source: str
    location: str
    interests: List[str]
    budget: int
    days: int
    transport_mode: str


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
# ✅ LIST CLEANUP
################################################
        elif isinstance(data["interests"], list):

            cleaned = []

            for item in data["interests"]:

                if "," in item:

                    cleaned.extend([

                    x.strip()

                    for x in item.split(",")

                    if x.strip()
            ])

                else:

                    cleaned.append(item.strip())

            data["interests"] = cleaned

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

        if not cleaned_plan:

            cleaned_plan = []

            places_per_day = max(
                1,
                len(cleaned_places) // data["days"]
            )

            for i in range(data["days"]):

                start = i * places_per_day

                end = start + places_per_day

                day_places = cleaned_places[start:end]

                if day_places:

                    cleaned_plan.append({

                        "places": day_places,

                        "hotel": {},

                        "food": {},

                        "local_transport": {}
                    })

        ################################################
        # 🚀 TRANSPORT INFO
        ################################################

        transport_info = generate_transport_data(

            source=data["source"],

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

            print(
                "⚠️ State Save Error:",
                str(e)
            )

        ################################################
        # 💰 ESTIMATED TOTAL COST
        ################################################

        hotel_total = 0
        food_total = 0
        local_transport_total = 0
        entry_fee_total = 0

        ################################################
        # 🏨 HOTEL COST
        ################################################

        for day in cleaned_plan:

            hotel_total += int(

                day.get("hotel", {})
                .get("price", 0)
            )

            ################################################
            # 🍽 FOOD COST
            ################################################

            food_total += (

                int(
                    day.get("food", {})
                    .get("price", 0)
                    ) * 3
            )

            ################################################
            # 🚕 LOCAL TRANSPORT
            ################################################

            local_transport_total += int(

                day.get("local_transport", {})
                .get("cost", 0)
            )

            ################################################
            # 🎟 ENTRY FEES
            ################################################

            for p in day.get("places", []):

                fee = str(
                    p.get("entry_fee", "Free")
                )

                if "₹" in fee:

                    try:

                        fee_value = int(

                            fee.replace("₹", "")
                            .replace("INR", "")
                            .replace(",", "")
                            .replace("Free", "0")
                            .strip()
                        )

                        entry_fee_total += fee_value

                    except:
                        pass

        ################################################
        # 🚆 TRAVEL COST
        ################################################

        travel_cost = 0

        try:

            options = transport_info.get(
                "options",
                []
            )

            if options:

                option = options[0]

                ################################################
                # TRAIN/BUS
                ################################################

                if "price" in option:

                    travel_cost = int(

                        str(option["price"])
                        .replace("₹", "")
                        .replace(",", "")
                        .strip()
                    )   

                ################################################
                # CAR
                ################################################

                elif "estimated_fuel_cost" in option:

                    travel_cost = int(

                        str(
                            option[
                                "estimated_fuel_cost"
                            ]
                        ).replace("₹", "")
                    )

        except Exception as e:

            print(
                "⚠️ Travel Cost Error:",
                str(e)
            )

        ################################################
        # 🧾 MISC COST
        ################################################

        misc_cost = 1000

        ################################################
        # 💰 GRAND TOTAL
        ################################################

        grand_total = (

            hotel_total
            + food_total
            + local_transport_total
            + entry_fee_total
            + travel_cost
            + misc_cost
        )

        ################################################
        # 🚨 BUDGET STATUS
        ################################################

        budget_exceeded = (
            grand_total > data["budget"]
        )

        ################################################
        # ✅ FINAL JSON RESPONSE
        ################################################

        final_response = {

            "status": "success",

            "source": data["source"],

            "destination": data["location"],

            "days": data["days"],

            "user_budget": data["budget"],

            "estimated_budget": grand_total,

            "budget_exceeded": budget_exceeded,

            "transport_mode": data[
                "transport_mode"
            ],

            "interests": data["interests"],

            ################################################
            # 🤖 AI ITINERARY
            ################################################

            "itinerary": result.get(
                "itinerary",
                ""
            ),

            ################################################
            # 📍 PLACES
            ################################################

            "places": cleaned_places,

            ################################################
            # 📅 DAILY PLAN
            ################################################

            "daily_plan": cleaned_plan,

            ################################################
            # 🚆 TRANSPORT INFO
            ################################################

            "travel_info": transport_info,

            ################################################
            # 💰 COST SUMMARY
            ################################################

            "cost_summary": {

                "hotel_total": hotel_total,

                "food_total": food_total,

                "local_transport_total":
                    local_transport_total,

                "entry_fee_total":
                    entry_fee_total,

                "travel_cost": travel_cost,

                "misc_cost": misc_cost,

                "grand_total": grand_total
            },

            ################################################
            # 📊 STATS
            ################################################

            "total_places":
                len(cleaned_places),

            "total_days":
                len(cleaned_plan)
        }

        ################################################
        # ✅ RETURN
        ################################################

        return final_response

    ####################################################
    # 🔴 GLOBAL ERROR
    ####################################################

    except Exception as e:

        print(
            "❌ AI ROUTE ERROR:",
            str(e)
        )

        raise HTTPException(

            status_code=500,

            detail="AI pipeline failed"
        )