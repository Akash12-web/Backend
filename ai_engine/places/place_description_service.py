from random import choice


DESCRIPTION_TEMPLATES = [

    "{} is famous for its breathtaking scenery and peaceful atmosphere.",

    "{} is one of the top-rated attractions known for photography and sightseeing.",

    "{} attracts travelers because of its cultural importance and beautiful surroundings.",

    "{} is a perfect destination for relaxation, local experiences, and nature lovers.",

    "{} offers visitors a memorable experience with scenic views and popular local attractions.",

    "{} is highly recommended for tourists looking for adventure and exploration.",

    "{} is well known for its vibrant atmosphere, food spots, and nearby attractions.",

    "{} provides an amazing travel experience with beautiful landscapes and tourist activities."
]


def get_place_description(place_name):

    try:

        return choice(
            DESCRIPTION_TEMPLATES
        ).format(place_name)

    except:

        return (
            f"{place_name} is a famous tourist attraction."
        )