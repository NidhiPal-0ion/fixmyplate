import streamlit as st
from api_client import RecipeDBClient
import time

DIETARY_EXCLUSIONS = {
    "Jain": ['onion', 'garlic', 'potato', 'carrot', 'radish', 'ginger', 'beetroot'],
    "Vegan": ['meat', 'poultry', 'fish', 'seafood', 'dairy', 'eggs', 'honey'],
    "Gluten-Free": ['wheat', 'barley', 'rye', 'oats', 'malt', 'semolina', 'couscous']
}

def get_dietary_exclusions():
    exclusions = []
    user_dna = st.session_state.get("user_dna", {})
    if user_dna:
        exclusions.extend(user_dna.get("allergies", []))
        diet = user_dna.get("diet")
        if diet in DIETARY_EXCLUSIONS:
            exclusions.extend(DIETARY_EXCLUSIONS[diet])
    return list(set(exclusions))

def identify_ingredients_from_image(uploaded_file):
    if uploaded_file is not None:
        with st.spinner("Analyzing image... This is a simulation."):
            time.sleep(2)
        return ["tomato", "cucumber", "onion"] # Placeholder result
    return []

def render():
    st.title("📷 Image-to-Recipe")
    
    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    uploaded_file = st.file_uploader(
        "Upload a picture of your ingredients",
        type=["jpg", "png", "jpeg"]
    )

    if uploaded_file:
        st.image(uploaded_file, caption="Your Uploaded Ingredients", use_column_width=True)
        
        if st.button("Find Recipes", use_container_width=True):
            ingredients = identify_ingredients_from_image(uploaded_file)
            
            if ingredients:
                st.info(f"Identified Ingredients: {', '.join(ingredients)}")
                
                client = RecipeDBClient()
                exclusions = get_dietary_exclusions()
                
                search_filters = {
                    "includeIngredients": ",".join(ingredients),
                    "excludeIngredients": ",".join(exclusions),
                    "limit": 10
                }
                
                with st.spinner("Searching for recipes that match your ingredients and diet..."):
                    recipes = client.search_recipes(search_filters)
                
                if recipes and "payload" in recipes and "data" in recipes["payload"]:
                    st.session_state.recommended_recipes = recipes["payload"]["data"]
                    st.session_state.page = "recommendations"
                    st.rerun()
                else:
                    st.warning("No recipes found matching the image and your dietary preferences.")
            else:
                st.error("Could not identify ingredients from the image. Please try another one.")
