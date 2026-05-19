import random


TRAINS = [

    "Vande Bharat Express",
    "Rajdhani Express",
    "Duronto Express",
    "Garib Rath Express",
    "Jan Shatabdi Express",
    "Intercity Express",
    "Superfast Express"
]


def generate_train_options(
    source,
    destination,
    distance_km,
    duration
):

    train = random.choice(TRAINS)

    price = max(
        200,
        int(distance_km * 1.2)
    )

    return [

        {

            "train_name": train,

            "source": source,

            "destination": destination,

            "distance": f"{distance_km} km",

            "duration": duration,

            "price": f"₹{price}",

            "seat_type": random.choice([

                "Sleeper",
                "3A",
                "2A",
                "CC"
            ])
        }

    ]