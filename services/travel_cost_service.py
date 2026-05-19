import random

########################################################
# 🏨 DYNAMIC HOTEL RECOMMENDATION
########################################################
def get_hotel_recommendation(

    hotels,

    budget,

    days=3
):

    ####################################################
    # 🔴 NO HOTELS
    ####################################################
    if not hotels:

        return {

            "name": "Budget Stay",

            "price": 1500,

            "lat": 0,

            "lng": 0
        }

    ####################################################
    # 💰 PER DAY HOTEL BUDGET
    ####################################################
    per_day_budget = int(
        budget * 0.35 / days
    )

    ####################################################
    # 🏨 CHEAP / PREMIUM FILTER
    ####################################################
    budget_hotels = []
    premium_hotels = []

    for hotel in hotels:

        ################################################
        # RANDOM PRICE
        ################################################
        estimated_price = random.randint(
            1000,
            8000
        )

        hotel["estimated_price"] = (
            estimated_price
        )

        ################################################
        # CHEAP
        ################################################
        if estimated_price <= per_day_budget:

            budget_hotels.append(hotel)

        ################################################
        # PREMIUM
        ################################################
        else:

            premium_hotels.append(hotel)

    ####################################################
    # ✅ WITHIN BUDGET
    ####################################################
    if budget_hotels:

        selected = random.choice(
            budget_hotels
        )

    ####################################################
    # 🔥 PREMIUM
    ####################################################
    else:

        selected = min(

            premium_hotels,

            key=lambda x:
            x["estimated_price"]
        )

    ####################################################
    # RETURN
    ####################################################
    return {

        "name":
            selected.get("name"),

        "price":
            selected.get(
                "estimated_price"
            ),

        "lat":
            selected.get("lat"),

        "lng":
            selected.get("lng"),

        "rating":
            selected.get("rating", 4.0)
    }


########################################################
# 🍽 DYNAMIC FOOD RECOMMENDATION
########################################################
def get_food_recommendation(

    restaurants,

    budget,

    days=3
):

    ####################################################
    # 🔴 NO RESTAURANTS
    ####################################################
    if not restaurants:

        return {

            "name": "Local Food Court",

            "price": 250,

            "lat": 0,

            "lng": 0
        }

    ####################################################
    # 💰 FOOD BUDGET
    ####################################################
    per_day_food_budget = int(
        budget * 0.20 / days
    )

    ####################################################
    # 🍽 FILTER
    ####################################################
    cheap_food = []
    premium_food = []

    for food in restaurants:

        ################################################
        # RANDOM PRICE
        ################################################
        estimated_price = random.randint(
            150,
            2500
        )

        food["estimated_price"] = (
            estimated_price
        )

        ################################################
        # CHEAP
        ################################################
        if estimated_price <= per_day_food_budget:

            cheap_food.append(food)

        ################################################
        # PREMIUM
        ################################################
        else:

            premium_food.append(food)

    ####################################################
    # ✅ CHEAP
    ####################################################
    if cheap_food:

        selected = random.choice(
            cheap_food
        )

    ####################################################
    # 🔥 PREMIUM
    ####################################################
    else:

        selected = min(

            premium_food,

            key=lambda x:
            x["estimated_price"]
        )

    ####################################################
    # RETURN
    ####################################################
    return {

        "name":
            selected.get("name"),

        "price":
            selected.get(
                "estimated_price"
            ),

        "lat":
            selected.get("lat"),

        "lng":
            selected.get("lng"),

        "rating":
            selected.get("rating", 4.0)
    }


########################################################
# 🚕 LOCAL TRANSPORT
########################################################
def get_local_transport(

    transport_mode="car",

    budget_level="budget"
):

    ####################################################
    # 🚗 CAR
    ####################################################
    if transport_mode == "car":

        if budget_level == "premium":

            return {

                "mode": "Private Cab",

                "cost":
                    random.randint(
                        500,
                        1500
                    )
            }

        return {

            "mode": "Mini Cab",

            "cost":
                random.randint(
                    200,
                    600
                )
        }

    ####################################################
    # 🚌 BUS
    ####################################################
    elif transport_mode == "bus":

        if budget_level == "premium":

            return {

                "mode": "AC Volvo Bus",

                "cost":
                    random.randint(
                        150,
                        400
                    )
            }

        return {

            "mode": "Local Bus",

            "cost":
                random.randint(
                    50,
                    150
                )
        }

    ####################################################
    # 🚆 TRAIN
    ####################################################
    elif transport_mode == "train":

        if budget_level == "premium":

            return {

                "mode": "Metro + Cab",

                "cost":
                    random.randint(
                        200,
                        500
                    )
            }

        return {

            "mode": "Local Train",

            "cost":
                random.randint(
                    80,
                    250
                )
        }

    ####################################################
    # DEFAULT
    ####################################################
    return {

        "mode": "Auto",

        "cost":
            random.randint(
                100,
                300
            )
    }


########################################################
# 💰 TOTAL BUDGET CALCULATOR
########################################################
def calculate_total_budget(

    hotel_total,

    food_total,

    local_transport_total,

    entry_fee_total,

    travel_cost,

    misc_cost=1000
):

    grand_total = (

        hotel_total +

        food_total +

        local_transport_total +

        entry_fee_total +

        travel_cost +

        misc_cost
    )

    return {

        "hotel_total":
            hotel_total,

        "food_total":
            food_total,

        "local_transport_total":
            local_transport_total,

        "entry_fee_total":
            entry_fee_total,

        "travel_cost":
            travel_cost,

        "misc_cost":
            misc_cost,

        "grand_total":
            grand_total
    }