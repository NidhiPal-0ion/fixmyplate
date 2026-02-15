import streamlit as st
from api_client import RecipeDBClient
import re

def render():
    st.title("👨‍🍳 Recipe Recommendations")
    
    if st.button("⬅️ Back"):
        # A more dynamic back button to return to the previous page
        # For simplicity, we'll go back to command_center
        st.session_state.page = "command_center"
        st.rerun()

    recommended_recipes_base = st.session_state.get("recommended_recipes", [])
    pantry_items = [item.lower() for item in st.session_state.get("pantry", [])]
    client = RecipeDBClient()
    
    if not recommended_recipes_base:
        st.warning("No recommendations to show. Try searching or adding items to your pantry!")
        return

    st.markdown("---")
    
    final_recipes_to_display = []
    with st.spinner("Curating your personalized recipe cards..."):
        for basic_recipe in recommended_recipes_base:
            recipe_id = basic_recipe.get("Recipe_id")
            if not recipe_id:
                continue

            details = client.get_details(recipe_id)
            if not details or "recipe" not in details:
                continue
                
            recipe_data = details["recipe"]
            ingredients_data = details.get("ingredients", [])

            # Hostel Mode Filtering
            if st.session_state.get("hostel_mode"):
                cook_time_str = recipe_data.get("cook_time", "0")
                cook_time = int(re.search(r'\d+', cook_time_str).group()) if re.search(r'\d+', cook_time_str) else 0
                if cook_time >= 15 or len(ingredients_data) >= 5:
                    continue

            final_recipes_to_display.append(details)

    if not final_recipes_to_display:
        st.info("After applying filters (like Hostel Mode), no recipes were left. Try a different search!")
        return
        
    for details in final_recipes_to_display:
        recipe_data = details["recipe"]
        ingredients_data = details.get("ingredients", [])
        
        missing_ingredients = [
            ing.get("ingredient", "unknown").capitalize()
            for ing in ingredients_data
            if ing.get("ingredient", "").lower() not in pantry_items
        ]

        with st.container(border=True):
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(recipe_data.get("img_url", "https://via.placeholder.com/400x400.png?text=No+Image"))
            
            with col2:
                st.subheader(recipe_data.get("Recipe_title", "Untitled Recipe"))
                st.markdown(f"**Cuisine:** {recipe_data.get('Region', 'N/A')} | **Time:** {recipe_data.get('total_time', 'N/A')} mins")
                if missing_ingredients:
                    st.warning(f"Missing: {', '.join(missing_ingredients[:3])}{'...' if len(missing_ingredients) > 3 else ''}")
                else:
                    st.success("You have all the ingredients!")

                if st.button("View Recipe", key=f"view_{recipe_data.get('Recipe_id')}", use_container_width=True):
                    st.session_state.selected_recipe_id = recipe_data.get('Recipe_id')
                    st.session_state.page = "recipe_view"
                    st.rerun()