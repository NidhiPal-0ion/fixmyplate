import os
import requests
from dotenv import load_dotenv
import streamlit as st

# Load environment variables from .env file
load_dotenv()

class RecipeDBClient:
    def __init__(self):
        self.recipedb_base_url = os.getenv("RECIPEDB_BASE_URL", "http://cosylab.iiitd.edu.in:6969")
        self.flavordb_base_url = os.getenv("FLAVORDB_BASE_URL", "http://cosylab.iiitd.edu.in:6969/flavordb")
        self.api_key = os.getenv("RECIPEDB_KEY")
        self.headers = {"Authorization": f"Bearer {self.api_key}"}

        if not self.api_key:
            st.error("RECIPEDB_KEY not found in environment variables. Please check your .env file.")
            self.api_key = "" # Prevent further errors

    def _send_request(self, base_url, endpoint, params=None, api_name="API"):
        if not base_url or not self.api_key:
            st.error(f"API Client not fully configured for {api_name}. Missing base URL or API Key.")
            return {}

        url = f"{base_url}{endpoint}"
        try:
            response = requests.get(url, headers=self.headers, params=params)

            if response.status_code == 200:
                st.toast('🚀 Connection Successful', icon="✅")
                return response.json()
            else:
                st.error(f"Error connecting to {api_name}: Status Code {response.status_code}. Response: {response.text}")
                return {}
        except requests.exceptions.RequestException as req_err:
            st.error(f"An unexpected error occurred with {api_name}: {req_err}")
        return {} # Return an empty dictionary on error

    def get_recipe_details(self, recipe_id):
        """
        Retrieves the complete details of a single recipe by its ID.
        """
        endpoint = f"/recipe2-api/search-recipe/{recipe_id}"
        return self._send_request(self.recipedb_base_url, endpoint, api_name="RecipeDB Details")

    def search_recipes(self, filters=None):
        """
        Searches for recipes based on various filters.
        Prioritizes ingredient-based endpoint if 'includeIngredients' or 'excludeIngredients' are present.
        """
        if filters is None:
            filters = {}

        # The prompt asks to apply dietary filters to *all* API calls.
        # The RecipeDB /recipebyingredient/by-ingredients-categories-title endpoint is the most flexible
        # for ingredient exclusions/inclusions. Other endpoints like search-recipe/:id do not take excludeIngredients.
        # Therefore, we funnel most searches through this one if ingredient filters are critical.
        endpoint = "/recipe2-api/recipebyingredient/by-ingredients-categories-title"
        query_params = {k: v for k, v in filters.items() if k in [
            "includeIngredients", "excludeIngredients", "includeCategories",
            "excludeCategories", "title", "page", "limit"
        ]}
        
        # Ensure includeIngredients is present if other filters are
        if not query_params.get("includeIngredients") and not query_params.get("excludeIngredients") \
           and not query_params.get("title") and not query_params.get("includeCategories") \
           and not query_params.get("excludeCategories"):
            # If no ingredient filters are given, maybe default to a general list?
            # Or use a different endpoint if no ingredient filters apply.
            # For now, if only 'title' is present, use by-title endpoint if that's more effective.
            if filters.get("title") and not (filters.get("includeIngredients") or filters.get("excludeIngredients")):
                endpoint = "/recipe2-api/recipe-bytitle/recipeByTitle"
                query_params = {k: v for k, v in filters.items() if k in ["title", "page", "limit"]}
            elif filters.get("diet") and not (filters.get("includeIngredients") or filters.get("excludeIngredients")):
                 endpoint = "/recipe2-api/recipe-diet/recipe-diet"
                 query_params = {k: v for k, v in filters.items() if k in ["diet", "page", "limit"]}
            else:
                # Fallback to general info search if no specific ingredient/title/diet filters
                endpoint = "/recipe2-api/recipe/recipesinfo"
                query_params = {k: v for k, v in filters.items() if k in ["page", "limit"]}

        # Clean up empty params
        query_params = {k: v for k, v in query_params.items() if v}

        return self._send_request(self.recipedb_base_url, endpoint, params=query_params, api_name="RecipeDB Search")

    def search_nostalgic_recipes(self, keywords=None, exclude_ingredients=None):
        """
        Searches for recipes based on nostalgic keywords with a 'Classic/Traditional' filter.
        """
        filters = {"limit": 20} # Fetch more to allow for filtering
        if keywords:
            filters["title"] = " ".join(keywords) # Use keywords in title search
        if exclude_ingredients:
            filters["excludeIngredients"] = ",".join(exclude_ingredients)
        
        # For 'Classic/Traditional', we'll rely on the API's search results and post-filtering
        # or hope that keywords like "Grandma's" naturally bring up traditional dishes.
        return self.search_recipes(filters)

    def get_substitutes(self, ingredient):
        """
        Fetches flavor pairings from FlavorDB, which can be interpreted as substitutes.
        """
        endpoint = "/food/by-alias"
        params = {"food_pair": ingredient}
        return self._send_request(self.flavordb_base_url, endpoint, params=params, api_name="FlavorDB")