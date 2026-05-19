import requests

from config.api_keys import (
    GOOGLE_API_KEY
)


########################################################
# 🚀 GOOGLE DISTANCE MATRIX
########################################################

def get_distance_and_duration(
    source,
    destination
):

    try:

        ################################################
        # API URL
        ################################################

        url = (
            "https://maps.googleapis.com/maps/api/"
            "distancematrix/json"
        )

        ################################################
        # PARAMS
        ################################################

        params = {

            "origins": source,

            "destinations": destination,

            "units": "metric",

            "key": GOOGLE_API_KEY
        }

        ################################################
        # API CALL
        ################################################

        response = requests.get(

            url,

            params=params,

            timeout=10
        )

        data = response.json()

        ################################################
        # VALIDATION
        ################################################

        rows = data.get("rows", [])

        if not rows:

            return None

        elements = rows[0].get(
            "elements",
            []
        )

        if not elements:

            return None

        element = elements[0]

        if element.get("status") != "OK":

            return None

        ################################################
        # DISTANCE
        ################################################

        distance_text = element[
            "distance"
        ]["text"]

        distance_value = element[
            "distance"
        ]["value"]

        ################################################
        # DURATION
        ################################################

        duration_text = element[
            "duration"
        ]["text"]

        ################################################
        # RETURN
        ################################################

        return {

            "distance_text":
                distance_text,

            "distance_km":
                round(
                    distance_value / 1000,
                    2
                ),

            "duration":
                duration_text
        }

    except Exception as e:

        print(
            "❌ Distance Matrix Error:",
            str(e)
        )

        return None