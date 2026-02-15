import requests
from config import FLAVOR_BASE_URL, HEADERS_FLAVOR

def get_pairings(ingredient):
    url = f"{FLAVOR_BASE_URL}/food/by-alias"
    params = {"food_pair": ingredient}

    response = requests.get(url, headers=HEADERS_FLAVOR, params=params)
    return response.json()

def get_flavor_profile(profile="sweet"):
    url = f"{FLAVOR_BASE_URL}/molecules_data/by-flavorProfile"
    params = {
        "flavorProfile": profile,
        "page": 0,
        "size": 20
    }

    response = requests.get(url, headers=HEADERS_FLAVOR, params=params)
    return response.json()