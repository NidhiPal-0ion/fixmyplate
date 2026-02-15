import requests
from config import RECIPE_BASE_URL, HEADERS_RECIPE

def search_recipes(cuisine=None, page=1, limit=10):
    url = f"{RECIPE_BASE_URL}/recipe/recipesinfo"
    params = {
        "page": page,
        "limit": limit
    }

    if cuisine:
        params["cuisine"] = cuisine

    response = requests.get(url, headers=HEADERS_RECIPE, params=params)
    return response.json()

def get_high_protein(min_protein=20):
    url = f"{RECIPE_BASE_URL}/protein/protein-range"
    params = {
        "min": min_protein,
        "max": 100,
        "page": 1,
        "limit": 10
    }

    response = requests.get(url, headers=HEADERS_RECIPE, params=params)
    return response.json()

def get_instructions(recipe_id):
    url = f"{RECIPE_BASE_URL}/recipe/instructions/{recipe_id}"
    response = requests.get(url, headers=HEADERS_RECIPE)
    return response.json()