import streamlit as st
from api_client import RecipeDBClient

MAIN_INGREDIENTS = ["chicken", "beef", "pork", "lamb", "fish", "paneer", "tofu", "shrimp"]

def render():
    st.title("🔄 Ingredient Substitution")
    
    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    ingredient_to_sub = st.session_state.get("ingredient_to_substitute", "")
    
    st.info(f"Finding alternatives for: **{ingredient_to_sub.capitalize()}**")
    
    client = RecipeDBClient()

    if ingredient_to_sub.lower() in MAIN_INGREDIENTS:
        st.subheader("This is a main ingredient! How about a similar dish instead?")
        
        # Suggesting alternative main ingredients
        if "chicken" in ingredient_to_sub.lower():
            alt_search = "paneer"
        elif "paneer" in ingredient_to_sub.lower():
            alt_search = "tofu"
        else:
            alt_search = "lentils"
            
        filters = {"includeIngredients": alt_search, "limit": 3}
        with st.spinner(f"Searching for {alt_search} dishes..."):
            recipes = client.search_recipes(filters)

        if recipes and "payload" in recipes and "data" in recipes["payload"]:
            st.write("Here are some ideas:")
            for recipe in recipes["payload"]["data"]:
                if st.button(recipe.get("Recipe_title", "Untitled"), key=f"similar_{recipe.get('Recipe_id')}"):
                    st.session_state.selected_recipe_id = recipe.get('Recipe_id')
                    st.session_state.page = "recipe_view"
                    st.rerun()
        else:
            st.warning(f"Could not find similar dishes with {alt_search}.")

    else:
        st.subheader("Molecular Matches from FlavorDB")
        with st.spinner(f"Analyzing molecular matches for {ingredient_to_sub}..."):
            substitutes = client.get_substitutes(ingredient_to_sub)
        
        if substitutes and "data" in substitutes:
            st.write("Here are some flavor-compatible alternatives:")
            for sub in substitutes["data"][:3]: # Show top 3
                st.success(f"**{sub.get('ingredient', 'Unknown').capitalize()}**")
                st.write(f"Scientific Reason: {sub.get('comment', 'Shares similar volatile compounds.')}")
        else:
            st.warning(f"No direct molecular substitutes found for {ingredient_to_sub}.")
            
    # Clear the substitution state after showing results
    if "ingredient_to_substitute" in st.session_state:
        del st.session_state.ingredient_to_substitute
