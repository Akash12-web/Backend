# ai_engine/llm/itinerary_generator.py

from google import genai
from config.api_keys import GEMINI_API_KEY
import random

########################################################
# 🚀 SAFE GEMINI INIT
########################################################

client = None

try:

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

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
        f"{location} SF Express",
        "Janmabhoomi Express",
        "Vande Bharat Express",
        "Garib Rath Express",
        "Duronto Express"
    ]

    return {

        "train_name":
            random.choice(train_names),

        "price":
            random.randint(300, 1200),

        "duration":
            random.randint(2, 12)
    }


########################################################
# 🚌 BUS GENERATOR
########################################################
def generate_bus_info(location):

    bus_names = [

        f"{location} Deluxe",
        f"{location} Super Luxury",
        f"{location} Express",
        f"{location} Sleeper",
        f"{location} Volvo",
        "APSRTC Super Luxury",
        "APSRTC Express",
        "Garuda Plus",
        "Orange Travels"
    ]

    return {

        "bus_name":
            random.choice(bus_names),

        "price":
            random.randint(400, 1800),

        "duration":
            random.randint(3, 15)
    }


########################################################
# 📍 PLACE DESCRIPTION
########################################################
def get_place_description(place):

    name = place.get("name", "")

    descriptions = [

        f"{name} is one of the most popular tourist attractions known for scenic beauty.",

        f"{name} offers a great experience for photography, sightseeing, and relaxation.",

        f"{name} is famous among travelers for its atmosphere and local culture.",

        f"{name} is a must-visit destination with excellent visitor reviews.",

        f"{name} is ideal for spending quality time with friends and family."
    ]

    return random.choice(descriptions)


########################################################
# 💰 ENTRY FEE PARSER
########################################################
def parse_entry_fee(value):

    if not value:
        return 0

    if isinstance(value, int):
        return value

    value = str(value).replace("₹", "").strip()

    if value.lower() == "free":
        return 0

    digits = "".join(
        ch for ch in value
        if ch.isdigit()
    )

    return int(digits) if digits else 0


########################################################
# 💰 BUDGET CALCULATOR
########################################################
def calculate_total_budget(
    daily_plan,
    days,
    transport_mode,
    train_info,
    bus_info
):

    hotel_total = 0
    food_total = 0
    local_transport_total = 0
    entry_fee_total = 0

    ####################################################
    # 📅 DAILY COSTS
    ####################################################
    for day_data in daily_plan:

        hotel = day_data.get(
            "hotel",
            {}
        )

        food = day_data.get(
            "food",
            {}
        )

        local_transport = day_data.get(
            "local_transport",
            {}
        )

        places = day_data.get(
            "places",
            []
        )

        ################################################
        # 🏨 HOTEL
        ################################################
        hotel_total += hotel.get(
            "price",
            0
        )

        ################################################
        # 🍽 FOOD
        ################################################
        food_total += (
            food.get("price", 0) * 3
        )

        ################################################
        # 🚕 LOCAL TRANSPORT
        ################################################
        local_transport_total += (
            local_transport.get("cost", 0)
        )

        ################################################
        # 🎟 ENTRY FEES
        ################################################
        for place in places:

            entry_fee_total += parse_entry_fee(
                place.get("entry_fee")
            )

    ####################################################
    # 🚆 INTERCITY TRANSPORT
    ####################################################
    travel_cost = 0

    if transport_mode == "train":

        travel_cost = (
            train_info["price"] * 2
        )

    elif transport_mode == "bus":

        travel_cost = (
            bus_info["price"] * 2
        )

    elif transport_mode == "car":

        travel_cost = random.randint(
            1500,
            4000
        )

    ####################################################
    # 🧾 MISCELLANEOUS
    ####################################################
    misc_cost = days * 300

    ####################################################
    # 💰 TOTAL
    ####################################################
    total_budget = (

        hotel_total
        + food_total
        + local_transport_total
        + entry_fee_total
        + travel_cost
        + misc_cost
    )

    return {

        "hotel_total": hotel_total,

        "food_total": food_total,

        "local_transport_total":
            local_transport_total,

        "entry_fee_total":
            entry_fee_total,

        "travel_cost":
            travel_cost,

        "misc_cost":
            misc_cost,

        "grand_total":
            total_budget
    }


########################################################
# 🚀 MAIN ITINERARY GENERATOR
########################################################
def generate_itinerary(daily_plan, user):

    ####################################################
    # 🚀 USER INPUTS
    ####################################################
    location = user.get(
        "location",
        "Unknown"
    )

    interests = user.get(
        "interests",
        ""
    )

    budget = user.get(
        "budget",
        5000
    )

    days = int(
        user.get(
            "days",
            len(daily_plan)
        )
    )

    transport_mode = str(
        user.get(
            "transport_mode",
            "car"
        )
    ).lower()

    ####################################################
    # 🔴 EMPTY PLAN
    ####################################################
    if not daily_plan:

        return "No itinerary generated."

    ####################################################
    # 🚗 TRANSPORT DATA
    ####################################################
    train_info = generate_train_info(location)

    bus_info = generate_bus_info(location)

    ####################################################
    # 💰 CALCULATE TOTAL BUDGET
    ####################################################
    cost_data = calculate_total_budget(

        daily_plan,
        days,
        transport_mode,
        train_info,
        bus_info
    )

    estimated_budget = cost_data[
        "grand_total"
    ]

    ####################################################
    # 🚨 BUDGET STATUS
    ####################################################
    budget_exceeded = (
        estimated_budget > budget
    )

    ####################################################
    # 🚀 GEMINI PROMPT
    ####################################################
    prompt = f"""
Create a detailed {days}-day travel itinerary.

Location: {location}
User Budget: ₹{budget}
Estimated Total Budget: ₹{estimated_budget}
Transport Mode: {transport_mode}
Interests: {interests}

IMPORTANT RULES:

1. Include:
- Morning
- Afternoon
- Evening

2. Include:
- Hotel recommendations with prices
- Food recommendations with prices
- Local transport with prices
- Tourist places with entry fees
- Miscellaneous expenses
- Intercity transport expenses

3. If estimated budget exceeds user budget:
- Clearly mention budget exceeded
- Provide complete estimated breakdown
- Suggest cheaper alternatives

4. If estimated budget is within budget:
- Generate normal detailed itinerary

5. Keep itinerary attractive and realistic.
"""

    ####################################################
    # 📅 DAILY PLAN
    ####################################################
    for i, day_data in enumerate(daily_plan):

        prompt += f"\nDAY {i+1}\n"

        places = day_data.get(
            "places",
            []
        )

        hotel = day_data.get(
            "hotel",
            {}
        )

        food = day_data.get(
            "food",
            {}
        )

        local_transport = day_data.get(
            "local_transport",
            {}
        )

        ################################################
        # 📍 PLACES
        ################################################
        for place in places[:4]:

            prompt += (
                f"- {place.get('name')} "
                f"(Entry Fee: "
                f"{place.get('entry_fee', 'Free')})\n"
            )

        ################################################
        # 🏨 HOTEL
        ################################################
        prompt += (
            f"Hotel: "
            f"{hotel.get('name')} "
            f"₹{hotel.get('price')}\n"
        )

        ################################################
        # 🍽 FOOD
        ################################################
        prompt += (
            f"Food: "
            f"{food.get('name')} "
            f"₹{food.get('price')}\n"
        )

        ################################################
        # 🚕 LOCAL TRANSPORT
        ################################################
        prompt += (
            f"Local Transport: "
            f"{local_transport.get('mode')} "
            f"₹{local_transport.get('cost')}\n"
        )

    ####################################################
    # 🚀 GEMINI CALL
    ####################################################
    if client:

        models = [

            "gemini-2.5-flash",

            "gemini-2.0-flash",

            "gemini-1.5-flash"
        ]

        for model_name in models:

            try:

                print(
                    f"🚀 Trying Gemini Model: "
                    f"{model_name}"
                )

                response = client.models.generate_content(

                    model=model_name,

                    contents=prompt
                )

                if (

                    hasattr(response, "text")

                    and response.text
                ):

                    print(
                        f"✅ Gemini Success: "
                        f"{model_name}"
                    )

                    return response.text

            except Exception as e:

                print(

                    f"❌ Gemini Failed "
                    f"({model_name}):",

                    str(e)
                )

                continue

    ####################################################
    # 🔥 FALLBACK
    ####################################################
    return build_fallback_itinerary(

        daily_plan,
        location,
        days,
        budget,
        estimated_budget,
        transport_mode,
        train_info,
        bus_info,
        cost_data,
        budget_exceeded
    )


########################################################
# 🚀 FALLBACK ITINERARY
########################################################
def build_fallback_itinerary(

    daily_plan,
    location,
    days,
    budget,
    estimated_budget,
    transport_mode,
    train_info,
    bus_info,
    cost_data,
    budget_exceeded
):

    ####################################################
    # 🚨 BUDGET STATUS
    ####################################################
    if budget_exceeded:

        text = (
            f"⚠️ Budget Alert for "
            f"{location}\n\n"
        )

        text += (
            f"💰 User Budget: ₹{budget}\n"
        )

        text += (
            f"💸 Estimated Budget: "
            f"₹{estimated_budget}\n\n"
        )

        text += (
            "The estimated trip cost exceeds "
            "your entered budget.\n\n"
        )

    else:

        text = (
            f"✅ {days}-Day Travel Plan "
            f"for {location}\n\n"
        )

        text += (
            f"💰 Budget: ₹{budget}\n"
        )

        text += (
            f"💸 Estimated Total: "
            f"₹{estimated_budget}\n\n"
        )

    ####################################################
    # 💰 BREAKDOWN
    ####################################################
    text += (
        "========================\n"
        "💰 BUDGET BREAKDOWN\n"
        "========================\n"
    )

    text += (
        f"🏨 Hotels: "
        f"₹{cost_data['hotel_total']}\n"
    )

    text += (
        f"🍽 Food: "
        f"₹{cost_data['food_total']}\n"
    )

    text += (
        f"🚕 Local Transport: "
        f"₹{cost_data['local_transport_total']}\n"
    )

    text += (
        f"🎟 Entry Fees: "
        f"₹{cost_data['entry_fee_total']}\n"
    )

    text += (
        f"🚆/🚌 Intercity Transport: "
        f"₹{cost_data['travel_cost']}\n"
    )

    text += (
        f"🧾 Miscellaneous: "
        f"₹{cost_data['misc_cost']}\n"
    )

    text += (
        f"\n💵 GRAND TOTAL: "
        f"₹{cost_data['grand_total']}\n\n"
    )

    ####################################################
    # 📅 DAILY PLAN
    ####################################################
    for i, day_data in enumerate(daily_plan):

        text += (
            "========================\n"
            f"DAY {i+1}\n"
            "========================\n\n"
        )

        places = day_data.get(
            "places",
            []
        )

        hotel = day_data.get(
            "hotel",
            {}
        )

        food = day_data.get(
            "food",
            {}
        )

        local_transport = day_data.get(
            "local_transport",
            {}
        )

        ################################################
        # 🌅 MORNING
        ################################################
        if len(places) > 0:

            place = places[0]

            text += (
                f"🌅 Morning:\n"
                f"{place['name']}\n"
                f"{get_place_description(place)}\n"
                f"🎟 Entry Fee: "
                f"{place.get('entry_fee', 'Free')}\n\n"
            )

        ################################################
        # 🌇 AFTERNOON
        ################################################
        if len(places) > 1:

            place = places[1]

            text += (
                f"🌇 Afternoon:\n"
                f"{place['name']}\n"
                f"{get_place_description(place)}\n"
                f"🎟 Entry Fee: "
                f"{place.get('entry_fee', 'Free')}\n\n"
            )

        ################################################
        # 🌃 EVENING
        ################################################
        if len(places) > 2:

            place = places[2]

            text += (
                f"🌃 Evening:\n"
                f"{place['name']}\n"
                f"{get_place_description(place)}\n"
                f"🎟 Entry Fee: "
                f"{place.get('entry_fee', 'Free')}\n\n"
            )

        ################################################
        # 🏨 HOTEL
        ################################################
        text += (
            f"🏨 Hotel:\n"
            f"- {hotel.get('name')}\n"
            f"- ₹{hotel.get('price')} / night\n\n"
        )

        ################################################
        # 🍽 FOOD
        ################################################
        text += (
            f"🍽 Restaurant/Food:\n"
            f"- {food.get('name')}\n"
            f"- Approx ₹{food.get('price')} "
            f"per meal\n\n"
        )

        ################################################
        # 🚕 LOCAL TRANSPORT
        ################################################
        text += (
            f"🚕 Local Transport:\n"
            f"- {local_transport.get('mode')}\n"
            f"- Approx ₹{local_transport.get('cost')}\n\n"
        )

        ################################################
        # 🚆 INTERCITY TRANSPORT
        ################################################
        if transport_mode == "train":

            text += (
                f"🚆 Train:\n"
                f"- {train_info['train_name']}\n"
                f"- Ticket ₹{train_info['price']}\n"
                f"- Duration "
                f"{train_info['duration']} hrs\n\n"
            )

        elif transport_mode == "bus":

            text += (
                f"🚌 Bus:\n"
                f"- {bus_info['bus_name']}\n"
                f"- Ticket ₹{bus_info['price']}\n"
                f"- Duration "
                f"{bus_info['duration']} hrs\n\n"
            )

        elif transport_mode == "car":

            fuel = random.randint(
                500,
                2500
            )

            text += (
                f"⛽ Fuel Estimate:\n"
                f"- ₹{fuel}\n\n"
            )

        ################################################
        # 🧾 MISC
        ################################################
        text += (
            "🧾 Miscellaneous:\n"
            "- Water, snacks, parking, "
            "shopping, etc.\n"
            "- Approx ₹300/day\n\n"
        )

    ####################################################
    # 💡 TIPS
    ####################################################
    text += (
        "========================\n"
        "💡 TRAVEL TIPS\n"
        "========================\n"
        "- Start early morning\n"
        "- Carry water bottle\n"
        "- Keep cash for local travel\n"
        "- Use Google Maps offline\n"
        "- Try local foods\n"
        "- Keep mobile charged\n"
    )

    ####################################################
    # ✅ FINAL
    ####################################################
    return text