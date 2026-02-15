import streamlit as st
from api_client import RecipeDBClient

DIETARY_EXCLUSIONS = {
    "Jain": ['onion', 'garlic', 'potato', 'carrot', 'radish', 'ginger', 'beetroot'],
    "Vegan": ['meat', 'poultry', 'fish', 'seafood', 'dairy', 'eggs', 'honey'],
    "Gluten-Free": ['wheat', 'barley', 'rye', 'oats', 'malt', 'semolina', 'couscous'],
    "Other": [] # Custom dietary preferences handled by parsing custom text input in get_dietary_exclusions
}

def get_dietary_exclusions():
    exclusions = []
    user_dna = st.session_state.get("user_dna", {})
    if user_dna:
        # Add explicit allergies
        for allergy in user_dna.get("allergies", []):
            exclusions.append(allergy.lower())
        if user_dna.get("allergies_custom"):
            exclusions.extend([a.strip().lower() for a in user_dna["allergies_custom"].split(",") if a.strip()])

        # Add diet-specific exclusions
        diet_pref = user_dna.get("diet")
        if diet_pref in DIETARY_EXCLUSIONS:
            exclusions.extend([item.lower() for item in DIETARY_EXCLUSIONS[diet_pref]])
        elif diet_pref == "Other":
            # Attempt to parse custom diet for exclusions
            custom_diet = user_dna.get("diet_custom", "").lower()
            if "no meat" in custom_diet or "vegetarian" in custom_diet:
                exclusions.extend([item.lower() for item in DIETARY_EXCLUSIONS["Vegetarian"]])
            if "no gluten" in custom_diet:
                exclusions.extend([item.lower() for item in DIETARY_EXCLUSIONS["Gluten-Free"]])
            # Add more custom parsing as needed
            
    # Remove duplicates
    return list(set(exclusions))

def render():
    st.title("🎬 Movie & Novel Dishes")
    
    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    st.subheader("Discover recipes inspired by your favorite fictional worlds!")

    # Input for Movie/Series/Novel Name (Mandatory)
    movie_name = st.text_input(
        "Enter Movie/Series/Novel Name (e.g., Ratatouille):", 
        key="movie_name_input",
        value=st.session_state.get("movie_name_input_value", "")
    )
    st.session_state.movie_name_input_value = movie_name

    # Input for Specific Dish Name (Optional)
    dish_name = st.text_input(
        "Enter a Specific Dish Name (Optional, e.g., Remy's Ratatouille):", 
        key="dish_name_input",
        value=st.session_state.get("dish_name_input_value", "")
    )
    st.session_state.dish_name_input_value = dish_name

    if st.button("Find Recipes", use_container_width=True):
        if not movie_name:
            st.warning("Please enter a Movie/Series/Novel Name to find recipes.")
        else:
            client = RecipeDBClient()
            
            # Get dietary exclusions from user_dna
            exclude_items = get_dietary_exclusions()
            
            with st.spinner(f"Searching for culinary inspirations from '{movie_name}'..."):
                # Use the new search_by_movie_theme function
                recipes = client.search_by_movie_theme(
                    movie_name=movie_name,
                    dish_name=dish_name,
                    exclude_ingredients=exclude_items
                )

            if recipes and "payload" in recipes and "data" in recipes["payload"]:
                st.session_state.recommended_recipes = recipes["payload"]["data"]
                st.session_state.page = "recommendations"
                st.rerun()
            else:
                st.warning(f"Couldn't find any recipes inspired by '{movie_name}' and '{dish_name}' given your dietary DNA. Try a different title or dish!")
                st.session_state.recommended_recipes = [] # Clear previous results
