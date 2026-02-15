import streamlit as st
from api_client import RecipeDBClient
import time # For simulating processing delay

DIETARY_EXCLUSIONS = {
    "Jain": ['onion', 'garlic', 'potato', 'carrot', 'radish', 'ginger', 'beetroot', 'tapioca', 'yam'],
    "Vegan": ['meat', 'poultry', 'fish', 'seafood', 'dairy', 'eggs', 'honey'],
    "Gluten-Free": ['wheat', 'barley', 'rye', 'oats', 'malt', 'brewer\'s yeast', 'semolina', 'couscous', 'spelt']
}

def get_applicable_exclusions(user_dna):
    """Generates a combined list of ingredients to exclude based on user's dietary DNA."""
    all_exclusions = []
    if user_dna:
        # Exclude specific allergies/aversions
        all_exclusions.extend([a.lower() for a in user_dna.get("allergies", [])])

        # Exclude based on dietary preference
        diet_pref = user_dna.get("dietary_preference")
        if diet_pref in DIETARY_EXCLUSIONS:
            all_exclusions.extend(DIETARY_EXCLUSIONS[diet_pref])
        
        # Handle custom dietary preference if it implies exclusions (e.g., if user typed "No Beef")
        custom_diet_pref = user_dna.get("dietary_preference_custom", "").lower()
        if "no beef" in custom_diet_pref:
            all_exclusions.append("beef")
        if "no pork" in custom_diet_pref:
            all_exclusions.append("pork")

    # Remove duplicates and return
    return list(set(all_exclusions))


def identify_ingredients_from_image(uploaded_file):
    """
    Placeholder function to simulate image processing and ingredient identification.
    In a real application, this would use an ML model.
    """
    if uploaded_file is not None:
        # Simulate processing time
        with st.spinner("Analyzing image..."):
            time.sleep(2) # Simulate network delay or ML processing
        
        # For demonstration, return a fixed set of ingredients or based on filename
        filename = uploaded_file.name.lower()
        if "vegetable" in filename or "salad" in filename:
            return ["tomato", "cucumber", "lettuce", "bell pepper"]
        elif "chicken" in filename:
            return ["chicken breast", "onion", "garlic", "ginger"]
        elif "pasta" in filename:
            return ["pasta", "tomato", "basil", "garlic"]
        else:
            return ["unknown ingredient"] # Generic fallback
    return []

def render():
    st.title("📷 Image-to-Recipe")

    # Back button
    if st.button("Back to Command Center", key="img_to_rec_back"):
        st.session_state.step = "command_center"
        st.rerun()

    st.subheader("Upload a food photo and find matching recipes!")

    uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "png", "jpeg"])

    if uploaded_file is not None:
        st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        if st.button("Find Recipes from Image", key="find_recipes_from_image_btn"):
            ingredients = identify_ingredients_from_image(uploaded_file)
            if ingredients:
                st.info(f"Identified ingredients: {', '.join(ingredients)}")
                client = RecipeDBClient()

                # Apply dietary exclusions from user DNA
                user_dna = st.session_state.get("user_dna", {})
                exclude_ingredients_from_dna = get_applicable_exclusions(user_dna)

                search_filters = {
                    "includeIngredients": ",".join(ingredients),
                    "excludeIngredients": ",".join(exclude_ingredients_from_dna),
                    "page": 1,
                    "limit": 10
                }
                recipes = client.search_recipes(search_filters)

                if recipes and "payload" in recipes and "data" in recipes["payload"]:
                    st.session_state.recommended_recipes = recipes["payload"]["data"]
                    st.session_state.step = "recommendations"
                    st.rerun()
                else:
                    st.warning("No recipes found based on the image and your dietary preferences.")
                    st.session_state.recommended_recipes = []
            else:
                st.warning("Could not identify ingredients from the image.")