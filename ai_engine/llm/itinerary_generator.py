# ai_engine/llm/itinerary_generator.py

from google import genai
from config.api_keys import GEMINI_API_KEY
import random
import json

########################################################
# 🚀 SAFE GEMINI INIT
########################################################

client = None

try:
    client = genai.Client(api_key=GEMINI_API_KEY)
    print("✅ Gemini initialized")
except Exception as e:
    print("❌ Gemini Init Error:", str(e))
    client = None


########################################################
# 🚆 TRAIN GENERATOR
########################################################
def generate_train_info(location):
    train_names = [
        f"{location} Express",
        f"{location} Superfast",
        f"{location} Intercity",
        f"{location} Passenger",
        "Vande Bharat Express",
        "Duronto Express"
    ]

    return {
        "train_name": random.choice(train_names),
        "price": random.randint(300, 1200),
        "duration": random.randint(2, 12)
    }


########################################################
# 🚌 BUS GENERATOR
########################################################
def generate_bus_info(location):
    bus_names = [
        f"{location} Deluxe",
        f"{location} Volvo",
        "APSRTC Super Luxury",
        "Orange Travels"
    ]

    return {
        "bus_name": random.choice(bus_names),
        "price": random.randint(400, 1800),
        "duration": random.randint(3, 15)
    }


########################################################
# 💰 BUDGET CALCULATOR (UNCHANGED)
########################################################
def parse_entry_fee(value):
    if not value:
        return 0
    if isinstance(value, int):
        return value

    value = str(value).replace("₹", "").strip()

    if value.lower() == "free":
        return 0

    digits = "".join(ch for ch in value if ch.isdigit())
    return int(digits) if digits else 0


def calculate_total_budget(daily_plan, days, transport_mode, train_info, bus_info):

    hotel_total = 0
    food_total = 0
    local_transport_total = 0
    entry_fee_total = 0

    for day_data in daily_plan:

        hotel_total += day_data.get("hotel", {}).get("price", 0)
        food_total += day_data.get("food", {}).get("price", 0) * 3
        local_transport_total += day_data.get("local_transport", {}).get("cost", 0)

        for place in day_data.get("places", []):
            entry_fee_total += parse_entry_fee(place.get("entry_fee"))

    travel_cost = 0

    if transport_mode == "train":
        travel_cost = train_info["price"] * 2
    elif transport_mode == "bus":
        travel_cost = bus_info["price"] * 2
    elif transport_mode == "car":
        travel_cost = random.randint(1500, 4000)

    misc_cost = days * 300

    total = hotel_total + food_total + local_transport_total + entry_fee_total + travel_cost + misc_cost

    return {
        "hotel_total": hotel_total,
        "food_total": food_total,
        "local_transport_total": local_transport_total,
        "entry_fee_total": entry_fee_total,
        "travel_cost": travel_cost,
        "misc_cost": misc_cost,
        "grand_total": total
    }


########################################################
# 🚀 MAIN ITINERARY GENERATOR
########################################################
def generate_itinerary(daily_plan, user):

    location = user.get("location", "Unknown")
    interests = user.get("interests", "")
    budget = user.get("budget", 5000)
    days = max(1, len(daily_plan))
    transport_mode = str(user.get("transport_mode", "car")).lower()

    if not daily_plan:
        return {"status": "error", "message": "No itinerary generated"}

    train_info = generate_train_info(location)
    bus_info = generate_bus_info(location)

    cost_data = calculate_total_budget(
        daily_plan,
        days,
        transport_mode,
        train_info,
        bus_info
    )

    estimated_budget = cost_data["grand_total"]
    budget_exceeded = estimated_budget > budget

    ########################################################
    # 🚀 STRICT JSON PROMPT (FIXED)
    ########################################################
    prompt = f"""
You are an AI travel planner.

Return ONLY valid JSON.

DO NOT add:
- markdown
- explanations
- comments
- extra text
- code blocks

IMPORTANT RULES:
- Use ONLY the provided cost_summary
- DO NOT calculate new budgets
- DO NOT modify estimated_budget
- DO NOT create additional totals
- DO NOT change travel_cost
- DO NOT change hotel costs
- DO NOT change food costs
- DO NOT change transport costs
- Keep all totals exactly same as provided

Return JSON in EXACTLY this format:

{{
  "status": "success",
  "destination": "{location}",
  "days": {days},
  "user_budget": {budget},
  "estimated_budget": {estimated_budget},
  "budget_exceeded": {str(budget_exceeded).lower()},
  "transport_mode": "{transport_mode}",
  "interests": "{interests}",

  "itinerary": [
    {{
      "day": 1,

      "places": [
        {{
          "time": "Morning",
          "name": "",
          "entry_fee": "",
          "description": ""
        }},
        {{
          "time": "Afternoon",
          "name": "",
          "entry_fee": "",
          "description": ""
        }},
        {{
          "time": "Evening",
          "name": "",
          "entry_fee": "",
          "description": ""
        }}
      ],

      "hotel": {{
        "name": "",
        "price": 0
      }},

      "food": {{
        "name": "",
        "price": 0
      }},

      "local_transport": {{
        "mode": "",
        "cost": 0
      }}
    }}
  ],

  "cost_summary": {cost_data}
}}

RULES:
- Output ONLY JSON
- No markdown
- No explanations
- No extra keys
- No additional budget calculations
- Keep estimated_budget EXACTLY {estimated_budget}
- Keep cost_summary EXACTLY same
"""

    ########################################################
    # 🚀 GEMINI CALL
    ########################################################
    if client:

        models = [
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-1.5-flash"
        ]

        for model_name in models:

            try:
                print(f"🚀 Trying Gemini Model: {model_name}")

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )

                if hasattr(response, "text") and response.text:

                    print(f"✅ Gemini Success: {model_name}")

                    return safe_json_parse(response.text)

            except Exception as e:
                print(f"❌ Gemini Failed ({model_name}):", str(e))
                continue

    ########################################################
    # 🔥 FALLBACK
    ########################################################
    return {
        "status": "fallback_used",
        "data": cost_data,
        "message": "Gemini unavailable"
    }


########################################################
# 🔥 SAFE JSON PARSER (NEW FIX)
########################################################
def safe_json_parse(text):
    try:
        return json.loads(text)
    except Exception:
        return {
            "status": "error",
            "message": "Invalid JSON from Gemini",
            "raw_output": text
        }