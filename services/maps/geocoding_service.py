# backend/services/maps/geocoding_service.py

import requests
from config.api_keys import GOOGLE_API_KEY


def geocode_address(address):
    """
    Convert address → lat/lng
    """

    url = "https://maps.googleapis.com/maps/api/geocode/json"

    params = {
        "address": address,
        "key": GOOGLE_API_KEY
    }

    try:
        res = requests.get(url, params=params)
        data = res.json()

        if data.get("status") != "OK":
            print("Geocode Error:", data)
            return None

        loc = data["results"][0]["geometry"]["location"]

        return {
            "lat": loc["lat"],
            "lng": loc["lng"]
        }

    except Exception as e:
        print("Geocode Exception:", str(e))
        return None


def reverse_geocode(lat, lng):
    """
    Convert lat/lng → address
    """

    url = "https://maps.googleapis.com/maps/api/geocode/json"

    params = {
        "latlng": f"{lat},{lng}",
        "key": GOOGLE_API_KEY
    }

    try:
        res = requests.get(url, params=params)
        data = res.json()

        if data.get("status") != "OK":
            print("Reverse Geocode Error:", data)
            return None

        return data["results"][0]["formatted_address"]

    except Exception as e:
        print("Reverse Geocode Exception:", str(e))
        return None