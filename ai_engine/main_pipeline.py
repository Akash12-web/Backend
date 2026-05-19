from ai_engine.places.google_places_service import fetch_places
from ai_engine.embeddings.embedding_model import get_embeddings
from ai_engine.embeddings.interest_matcher import match_interests
from ai_engine.sentiment.sentiment_analyzer import analyze_sentiment
from ai_engine.ranking.ranking_engine import rank_places
from ai_engine.routing.route_optimizer import optimize_route
from ai_engine.context.context_reranker import rerank_with_context
from ai_engine.llm.itinerary_generator import generate_itinerary
from ai_engine.utils.helpers import split_by_days

########################################################
# ⭐ NEW IMPORTS
########################################################
from services.transport.transport_service import (
    generate_transport_data
)

from ai_engine.places.place_description_service import (
    get_place_description
)

from ai_engine.pricing.entry_fee_service import (
    get_entry_fee
)

from services.travel_cost_service import (
    get_food_recommendation,
    get_hotel_recommendation,
    get_local_transport,
    calculate_total_budget
)


########################################################
# 🚀 REMOVE DUPLICATES
########################################################
def remove_duplicates(places):

    seen = set()
    unique = []

    for p in places:

        if not isinstance(p, dict):
            continue

        name = (p.get("name") or "").lower().strip()

        clean_name = (
            name.replace("restaurant", "")
            .replace("hotel", "")
            .replace("lodge", "")
            .replace("resort", "")
            .replace("-", "")
            .strip()
        )

        lat = p.get("lat")
        lng = p.get("lng")

        key = f"{clean_name}_{round(lat or 0,3)}_{round(lng or 0,3)}"

        if key not in seen:
            seen.add(key)
            unique.append(p)

    return unique


########################################################
# 🚀 FILTER LOW QUALITY PLACES
########################################################
def filter_places(places):

    filtered = []

    for p in places:

        if not isinstance(p, dict):
            continue

        name = (p.get("name") or "").lower()

        rating = float(p.get("rating", 0) or 0)

        reviews = int(
            p.get("user_ratings_total", 0) or 0
        )

        junk_keywords = [
            "oyo",
            "pg",
            "hostel",
            "dormitory",
            "mess"
        ]

        if any(x in name for x in junk_keywords):
            continue

        if rating and rating < 3.5:
            continue

        if reviews and reviews < 20:
            continue

        filtered.append(p)

    return filtered


########################################################
# 🚀 CATEGORY BALANCER
########################################################
def balance_categories(places):

    tourist = []
    food = []
    hotels = []

    for p in places:

        place_type = str(
            p.get("type", "")
        ).lower()

        ####################################################
        # 🍽 FOOD
        ####################################################
        if (
            "restaurant" in place_type
            or "food" in place_type
            or "cafe" in place_type
        ):
            food.append(p)

        ####################################################
        # 🏨 HOTELS
        ####################################################
        elif (
            "hotel" in place_type
            or "resort" in place_type
        ):
            hotels.append(p)

        ####################################################
        # 📍 TOURIST
        ####################################################
        else:
            tourist.append(p)

    return (
        tourist[:20]
        + food[:10]
        + hotels[:5]
    )


########################################################
# 🚀 SAFE DAY SPLITTER
########################################################
def safe_split_days(places, days):

    if not places:
        return []

    days = max(1, days)

    if len(places) < days:
        days = len(places)

    try:

        return split_by_days(
            places,
            days
        )

    except Exception as e:

        print("❌ split_by_days failed:", str(e))

        chunk_size = max(
            1,
            len(places) // days
        )

        result = []

        for i in range(
            0,
            len(places),
            chunk_size
        ):

            result.append(
                places[i:i + chunk_size]
            )

        return result


########################################################
# 🚀 ADD PLACE DESCRIPTIONS + ENTRY FEES
########################################################
def enrich_place_descriptions(places):

    enriched = []

    for place in places:

        try:

            place_name = place.get("name", "")

            description = get_place_description(
                place_name
            )

            entry_fee = get_entry_fee(
                place_name
            )

            place["description"] = description

            place["entry_fee"] = entry_fee

        except Exception as e:

            print(
                "❌ Description Error:",
                e
            )

            place["description"] = (
                "Popular tourist destination."
            )

            place["entry_fee"] = "Free"

        enriched.append(place)

    print("✅ Entry fees added:")
    print(enriched[:2])

    return enriched


########################################################
# 🚀 BUILD TRANSPORT DATA
########################################################
def build_transport_data(

    places,
    source_location,
    transport_mode
):

    travel_info = []

    for place in places[:10]:

        try:

            transport_data = (
                generate_transport_data(

                    source_location=source_location,

                    destination=place.get(
                        "name",
                        "Unknown"
                    ),

                    transport_mode=transport_mode
                )
            )

            travel_info.append({

                "destination": place.get(
                    "name",
                    "Unknown"
                ),

                "transport": transport_data
            })

        except Exception as e:

            print(
                "❌ Transport Error:",
                str(e)
            )

    return travel_info


########################################################
# 🚀 MAIN PIPELINE
########################################################
def run_pipeline(user_input):

    try:

        ####################################################
        # 🚀 INPUTS
        ####################################################
        location = str(
            user_input.get("location", "")
        ).strip()

        interests = user_input.get(
            "interests",
            ""
        )

        budget = int(
            user_input.get("budget", 5000)
        )

        if budget < 5000:
            budget = 5000

        days = int(
            user_input.get("days", 3)
        )

        transport_mode = str(
            user_input.get(
                "transport_mode",
                "car"
            )
        ).lower()

        ####################################################
        # 🔴 VALIDATION
        ####################################################
        if not location:

            return {

                "status": "error",

                "itinerary":
                    "Invalid location provided",

                "places": [],

                "daily_plan": [],

                "travel_info": [],

                "total_days": 0
            }

        ####################################################
        # 🚀 INTERESTS
        ####################################################
        if isinstance(interests, list):

            interests_text = ", ".join(
                interests
            )

        else:

            interests_text = str(
                interests
            )

        ####################################################
        # 🚀 FETCH PLACES
        ####################################################
        places = fetch_places(location)

        print(
            f"📍 Raw places fetched: "
            f"{len(places)}"
        )

        ####################################################
        # 🔴 NO PLACES
        ####################################################
        if not places:

            return {

                "status": "error",

                "itinerary":
                    "No places found",

                "places": [],

                "daily_plan": [],

                "travel_info": [],

                "total_days": 0
            }

        ####################################################
        # 🧹 CLEANING
        ####################################################
        places = remove_duplicates(places)

        places = filter_places(places)

        places = balance_categories(places)

        places = enrich_place_descriptions(
            places
        )

        print(
            f"🧹 Cleaned places: "
            f"{len(places)}"
        )

        ####################################################
        # 🧠 DAY LOGIC
        ####################################################
        MIN_PLACES_PER_DAY = 3

        total_places = len(places)

        if total_places < days * MIN_PLACES_PER_DAY:

            days = max(
                1,
                total_places // MIN_PLACES_PER_DAY
            )

        days = max(1, days)

        print(
            f"🧠 Adjusted Days: {days}"
        )

        ####################################################
        # 🚀 LIMIT
        ####################################################
        max_places = days * 5

        places = places[:max_places]

        ####################################################
        # 🧠 EMBEDDINGS
        ####################################################
        try:

            place_texts = [

                (
                    (p.get("description") or "")
                    + " "
                    + (p.get("name") or "")
                )

                for p in places
            ]

            place_embeddings = (
                get_embeddings(
                    place_texts
                )
            )

            user_embedding = (
                get_embeddings(
                    [interests_text]
                )[0]
            )

        except Exception as e:

            print(
                "❌ Embedding Error:",
                str(e)
            )

            place_embeddings = []

            user_embedding = []

        ####################################################
        # 🎯 RANKING
        ####################################################
        try:

            matched = match_interests(

                user_embedding,

                place_embeddings,

                places
            )

            sentiment = (
                analyze_sentiment(
                    matched
                )
            )

            ranked = rank_places(
                sentiment
            )

        except Exception as e:

            print(
                "❌ Ranking Error:",
                str(e)
            )

            ranked = places

        ####################################################
        # 🗺 ROUTING
        ####################################################
        try:

            routed = optimize_route(
                ranked
            )

        except Exception as e:

            print(
                "❌ Routing Error:",
                str(e)
            )

            routed = ranked

        ####################################################
        # 🧠 CONTEXT
        ####################################################
        try:

            final_places = (
                rerank_with_context(
                    routed
                )
            )

        except Exception as e:

            print(
                "❌ Context Error:",
                str(e)
            )

            final_places = routed

        ####################################################
        # 📅 SPLIT DAYS
        ####################################################
        split_places = safe_split_days(
            final_places,
            days
        )

        ####################################################
        # 🚀 DAILY PLAN
        ####################################################
        daily_plan = []

        ####################################################
        # 🏨 HOTEL FILTER
        ####################################################
        hotel_places = [

            p for p in final_places

            if "hotel" in str(
                p.get("type", "")
            ).lower()
        ]

        ####################################################
        # 🍽 RESTAURANT FILTER
        ####################################################
        restaurant_places = [

            p for p in final_places

            if (
                "restaurant" in str(
                    p.get("type", "")
                ).lower()

                or

                "food" in str(
                    p.get("type", "")
                ).lower()
            )
        ]

        ####################################################
        # 📅 BUILD PLAN
        ####################################################
        for day_places in split_places:

            ################################################
            # 💰 BUDGET LEVEL
            ################################################
            budget_level = "budget"

            if budget > 15000:
                budget_level = "premium"

            ################################################
            # 🏨 HOTEL
            ################################################
            hotel = get_hotel_recommendation(

                hotels=hotel_places,

                budget=budget,

                days=days
            )

            ################################################
            # 🍽 FOOD
            ################################################
            food = get_food_recommendation(

                restaurants=restaurant_places,

                budget=budget,

                days=days
            )

            ################################################
            # 🚕 LOCAL TRANSPORT
            ################################################
            local_transport = get_local_transport(

                transport_mode=transport_mode,

                budget_level=budget_level
            )

            ################################################
            # ✅ DAILY PLAN
            ################################################
            daily_plan.append({

                "places": day_places,

                "hotel": hotel,

                "food": food,

                "local_transport":
                    local_transport
            })

        print("✅ DAILY PLAN CREATED")

        ####################################################
        # 🚆 TRAVEL INFO
        ####################################################
        travel_info = build_transport_data(

            final_places,

            location,

            transport_mode
        )

        ####################################################
        # 🤖 ITINERARY
        ####################################################
        try:

            llm_response = generate_itinerary(

            daily_plan,

            user_input
)

####################################################
# ✅ CLEAN LLM RESPONSE
####################################################
            if isinstance(llm_response, dict):

                itinerary = llm_response.get(
                "itinerary",
                []
            )

            else:

                itinerary = []

        except Exception as e:

            print(
                "❌ LLM Error:",
                str(e)
            )

            itinerary = (
                f"{days}-Day Travel Plan "
                f"for {location}"
            )

        ####################################################
        # 💰 HOTEL TOTAL
        ####################################################
        hotel_total = sum(

            d["hotel"].get("price", 0)

            for d in daily_plan
        )

        ####################################################
        # 🍽 FOOD TOTAL
        ####################################################
        food_total = sum(

            d["food"].get("price", 0)

            for d in daily_plan
        )

        ####################################################
        # 🚕 LOCAL TRANSPORT TOTAL
        ####################################################
        local_transport_total = sum(

            d["local_transport"].get(
                "cost",
                0
            )

            for d in daily_plan
        )

        ####################################################
        # 🎟 ENTRY FEES
        ####################################################
        entry_fee_total = 0

        for p in final_places:

            fee = str(
                p.get(
                    "entry_fee",
                    "0"
                )
            )

            try:

                fee = (
                    fee.replace("₹", "")
                    .replace("INR", "")
                    .replace("Free", "0")
                    .replace(",", "")
                    .strip()
                )

                if fee.isdigit():
                    entry_fee_total += int(fee)

            except:
                pass

        ####################################################
        # 🚆 TRAVEL COST
        ####################################################
        travel_cost = 0

        try:

            if travel_info:

                first_transport = (
                    travel_info[0]
                    .get("transport", {})
                )

                options = first_transport.get(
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
                            option["price"]
                        )

                    ################################################
                    # CAR
                    ################################################
                    elif "estimated_fuel_cost" in option:

                        fuel_cost = str(
                            option[
                                "estimated_fuel_cost"
                            ]
                        )

                        fuel_cost = (
                            fuel_cost
                            .replace("₹", "")
                            .replace(",", "")
                            .strip()
                        )

                        travel_cost = int(
                            fuel_cost
                        )

        except Exception as e:

            print(
                "⚠️ Travel Cost Error:",
                str(e)
            )

        ####################################################
        # 💰 FINAL COST SUMMARY
        ####################################################
        cost_summary = calculate_total_budget(

            hotel_total=hotel_total,

            food_total=food_total,

            local_transport_total=
                local_transport_total,

            entry_fee_total=
                entry_fee_total,

            travel_cost=travel_cost,

            misc_cost=1000
        )

        ####################################################
        # ✅ FINAL RESPONSE
        ####################################################
        return {

            "status": "success",

            "destination": location,

            "days": days,

            "user_budget": budget,

            "estimated_budget":
                cost_summary["grand_total"],

            "budget_exceeded":
                cost_summary["grand_total"] > budget,

            "transport_mode":
                transport_mode,

            "itinerary": itinerary,

            "places": final_places,

            "daily_plan": daily_plan,

            "travel_info": travel_info,

            "cost_summary": cost_summary,

            "total_places":
                len(final_places),

            "total_days":
                len(daily_plan)
        }

    ########################################################
    # 🔴 GLOBAL ERROR
    ########################################################
    except Exception as e:

        print(
            "❌ Main Pipeline Error:",
            str(e)
        )

        return {

            "status": "error",

            "itinerary":
                "Pipeline failed",

            "places": [],

            "daily_plan": [],

            "travel_info": [],

            "total_days": 0
        }