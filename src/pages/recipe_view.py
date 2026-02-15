import streamlit as st
from api_client import RecipeDBClient

def render():
    st.title("📖 Recipe Details")

    if st.button("⬅️ Back to Recommendations"):
        st.session_state.page = "recommendations"
        st.rerun()

    recipe_id = st.session_state.get("selected_recipe_id")
    if not recipe_id:
        st.error("No recipe selected. Please go back and select a recipe.")
        return

    client = RecipeDBClient()
    with st.spinner("Loading your recipe..."):
        details = client.get_details(recipe_id)

    if not details or "recipe" not in details:
        st.error("Could not load recipe details. The recipe might be unavailable.")
        return

    recipe = details["recipe"]
    ingredients = details.get("ingredients", [])
    
    st.header(recipe.get("Recipe_title", "Untitled Recipe"))
    st.image(recipe.get("img_url", "https://via.placeholder.com/600x400.png?text=No+Image"))
    
    # Nutrition Metrics
    st.subheader("Nutrition Facts")
    nut_cols = st.columns(4)
    nut_cols[0].metric("Calories", f"{float(recipe.get('Calories', 0)):.0f} kcal")
    nut_cols[1].metric("Protein", f"{float(recipe.get('Protein (g)', 0)):.1f} g")
    nut_cols[2].metric("Carbs", f"{float(recipe.get('Carbohydrate, by difference (g)', 0)):.1f} g")
    nut_cols[3].metric("Fat", f"{float(recipe.get('Total lipid (fat) (g)', 0)):.1f} g")

    # Ingredients & Substitution
    st.subheader("Ingredients")
    pantry_items = st.session_state.get("pantry", [])
    for ing in ingredients:
        ing_name = ing.get("ingredient", "unknown")
        if ing_name.lower() in [p.lower() for p in pantry_items]:
            st.markdown(f"✅ {ing.get('ingredient_Phrase', ing_name)}")
        else:
            col1, col2 = st.columns([0.8, 0.2])
            col1.warning(f"❌ {ing.get('ingredient_Phrase', ing_name)}")
            if col2.button("Swap", key=f"swap_{ing_name}", use_container_width=True):
                st.session_state.ingredient_to_substitute = ing_name
                st.session_state.page = "substitution"
                st.rerun()

    # Instructions & Progress Bar
    st.subheader("Instructions")
    instructions = [step.strip() for step in recipe.get("Processes", "").split("||") if step.strip()]
    if not instructions:
        st.info("No detailed instructions available for this recipe.")
    else:
        if f"steps_{recipe_id}" not in st.session_state:
            st.session_state[f"steps_{recipe_id}"] = [False] * len(instructions)
        
        for i, step in enumerate(instructions):
            is_done = st.checkbox(step, key=f"step_{recipe_id}_{i}")
            st.session_state[f"steps_{recipe_id}"][i] = is_done
            
        completed_count = sum(st.session_state[f"steps_{recipe_id}"])
        progress = completed_count / len(instructions) if instructions else 0
        st.progress(progress, text=f"{completed_count} of {len(instructions)} steps done!")