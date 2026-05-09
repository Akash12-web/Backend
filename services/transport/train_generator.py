import random


TRAINS = [

    "Vande Bharat Express",
    "Rajdhani Express",
    "Duronto Express",
    "Garib Rath Express",
    "Jan Shatabdi Express",
    "Konkan Railway Express",
    "Intercity Express",
    "Superfast Express"
]


def generate_train_options(
    source,
    destination
):

    train = random.choice(TRAINS)

    return [

        {
            "train_name": train,

            "source": source,

            "destination": destination,

            "price": random.randint(250, 2500),

            "duration": f"{random.randint(4,18)} hrs",

            "seat_type": random.choice([
                "Sleeper",
                "3A",
                "2A",
                "CC"
            ])
        }

    ]