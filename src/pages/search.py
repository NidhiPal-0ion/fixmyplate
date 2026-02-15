import streamlit as st
from api_client import RecipeDBClient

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

def render():
    st.title("🔎 Recipe Search")

    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    with st.sidebar:
        st.header("Search Filters")

        # Cuisine
        cuisine_options = ["Any", "Indian", "Italian", "Mexican", "Chinese", "Others"]
        selected_cuisine = st.radio("Cuisine:", cuisine_options, key="cuisine_radio")
        
        custom_cuisine = ""
        if selected_cuisine == "Others":
            custom_cuisine = st.text_input("Specify cuisine:", key="custom_cuisine_input")

        # Goals
        goal_options = ["Quick & Easy", "High Protein", "Low Carb", "Weight Loss", "Others"]
        selected_goals = st.multiselect("Goals:", goal_options, key="goals_multiselect")
        
        custom_goals = ""
        if "Others" in selected_goals:
            custom_goals = st.text_input("Specify other goals (comma-separated):", key="custom_goals_input")

        # Ingredients
        st.write("Include Ingredients:")
        include_ingredients_pills = st.pills(
            "Select ingredients to include:",
            ["Chicken", "Paneer", "Tofu", "Lentils", "Spinach", "Tomato"]
        )

        apply_filters = st.button("Apply Filters", use_container_width=True)

    if apply_filters:
        client = RecipeDBClient()
        filters = {"limit": 15}

        # Handle Cuisine
        final_cuisine = custom_cuisine if selected_cuisine == "Others" else selected_cuisine
        if final_cuisine and final_cuisine != "Any":
            # The API doesn't have a direct "cuisine" filter, but 'region' can be used.
            # We will use the 'title' filter as a proxy for now.
            filters["title"] = final_cuisine
        
        # Handle Goals
        final_goals = [g for g in selected_goals if g != "Others"]
        if custom_goals:
            final_goals.extend([g.strip() for g in custom_goals.split(",")])
        
        # The API doesn't have a direct 'goal' filter. This would typically be
        # mapped to tags, diet types, or calorie/time limits.
        # For "High Protein", we could sort results. For "Quick & Easy", filter by time.
        # For this implementation, we will pass diet-related goals to the 'diet' filter.
        for goal in final_goals:
            if goal.lower() in ["vegan", "vegetarian", "keto"]:
                filters["diet"] = goal.lower()

        # Handle Ingredients
        if include_ingredients_pills:
            filters["includeIngredients"] = ",".join(include_ingredients_pills)
        
        # Handle Dietary Exclusions from DNA
        filters["excludeIngredients"] = ",".join(get_dietary_exclusions())
        
        with st.spinner("Finding the perfect recipes for you..."):
            recipes = client.search_recipes(filters)

        if recipes and "payload" in recipes and "data" in recipes["payload"]:
            st.session_state.recommended_recipes = recipes["payload"]["data"]
            st.session_state.page = "recommendations"
            st.rerun()
        else:
            st.warning("No recipes found for your specific criteria. Try broadening your search!")
            st.session_state.recommended_recipes = []
    
    st.info("Use the sidebar to filter recipes based on your preferences.")
