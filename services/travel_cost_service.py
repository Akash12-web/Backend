import random

##################################################
# 🏨 HOTEL RECOMMENDATION
##################################################
def get_hotel_recommendation(

    city,

    budget=5000
):

    hotels = [

        {
            "name": f"{city} Grand Hotel",
            "price": random.randint(1500, 4000)
        },

        {
            "name": f"{city} Residency",
            "price": random.randint(1200, 3500)
        },

        {
            "name": f"{city} Comfort Inn",
            "price": random.randint(1000, 3000)
        }
    ]

    ################################################
    # 💰 FILTER BY BUDGET
    ################################################
    filtered_hotels = [

        h for h in hotels

        if h["price"] <= budget
    ]

    ################################################
    # 🔴 FALLBACK
    ################################################
    if not filtered_hotels:

        filtered_hotels = hotels

    return random.choice(
        filtered_hotels
    )


##################################################
# 🍽 FOOD RECOMMENDATION
##################################################
def get_food_recommendation(city):

    foods = [

        {
            "name": "Local Thali",
            "price": random.randint(150, 400)
        },

        {
            "name": "Famous Biryani",
            "price": random.randint(200, 500)
        },

        {
            "name": "Street Food Combo",
            "price": random.randint(100, 250)
        }
    ]

    return random.choice(foods)


##################################################
# 🚕 LOCAL TRANSPORT
##################################################
def get_local_transport(

    transport_mode="car"
):

    ################################################
    # 🚗 CAR
    ################################################
    if transport_mode == "car":

        return {

            "mode": "Cab",

            "cost":
                random.randint(
                    200,
                    600
                )
        }

    ################################################
    # 🚌 BUS
    ################################################
    elif transport_mode == "bus":

        return {

            "mode": "Bus",

            "cost":
                random.randint(
                    50,
                    200
                )
        }

    ################################################
    # 🚆 TRAIN
    ################################################
    elif transport_mode == "train":

        return {

            "mode": "Train",

            "cost":
                random.randint(
                    100,
                    300
                )
        }

    ################################################
    # 🔴 DEFAULT
    ################################################
    return {

        "mode": "Auto",

        "cost":
            random.randint(
                80,
                250
            )
    }