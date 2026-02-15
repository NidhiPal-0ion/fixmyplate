import streamlit as st
from api_client import RecipeDBClient
import time # For simulating delays

DIETARY_EXCLUSIONS = {
    "Jain": ['onion', 'garlic', 'potato', 'carrot', 'radish', 'ginger', 'beetroot', 'tapioca', 'yam'],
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

def analyze_image(uploaded_file):
    """Placeholder for AI vision model."""
    if uploaded_file:
        st.info("Simulating image analysis...")
        time.sleep(1) # Simulate delay
        # Based on a very simple keyword check in filename
        filename = uploaded_file.name.lower()
        if "vegetable" in filename or "salad" in filename:
            return ["tomato", "lettuce", "cucumber"]
        elif "fruit" in filename:
            return ["apple", "banana"]
        elif "meat" in filename or "chicken" in filename:
            return ["chicken breast"]
        elif "dairy" in filename:
            return ["milk", "cheese"]
        return ["flour", "sugar"] # Default or unknown
    return []

def speech_to_text_placeholder():
    """Placeholder for speech-to-text."""
    st.info("Simulating voice input... say 'add tomato and onion'")
    time.sleep(2)
    return ["tomato", "onion"] # Placeholder result

def get_matches(ingredients_list):
    client = RecipeDBClient()
    user_dna_exclusions = get_dietary_exclusions()
    
    valid_pantry_ingredients = []
    excluded_by_dna = []

    # DNA Check & Filter
    for ing in ingredients_list:
        if ing.lower() in user_dna_exclusions:
            st.markdown(f"<p style='color:red; font-weight:bold;'>⚠️ Warning: '{ing}' conflicts with your Dietary DNA (e.g., Vegan, Jain, Allergy). Excluding from search.</p>", unsafe_allow_html=True)
            excluded_by_dna.append(ing)
        else:
            valid_pantry_ingredients.append(ing)

    if not valid_pantry_ingredients:
        st.warning("No ingredients left after applying your Dietary DNA filters. Cannot search for recipes.")
        return []

    # RecipeDB Search
    search_filters = {
        "includeIngredients": ",".join(valid_pantry_ingredients),
        "excludeIngredients": ",".join(user_dna_exclusions), # Still pass exclusions to API
        "limit": 50 # Fetch more to allow for 60% match filtering
    }
    
    raw_recipes = client.search_recipes(search_filters)
    
    if not raw_recipes or "payload" not in raw_recipes or "data" not in raw_recipes["payload"]:
        return []

    all_potential_recipes = raw_recipes["payload"]["data"]
    
    matching_recipes = []
    
    with st.spinner("Refining recipes based on your pantry and DNA..."):
        for basic_recipe in all_potential_recipes:
            recipe_id = basic_recipe.get("Recipe_id")
            if not recipe_id:
                continue
            
            # Fetch full details to check all ingredients
            full_details = client.get_recipe_details(recipe_id)
            if not full_details or "ingredients" not in full_details:
                continue
            
            recipe_ingredients_lower = [ing.get("ingredient", "").lower() for ing in full_details["ingredients"]]
            
            matched_count = 0
            for pantry_ing in valid_pantry_ingredients:
                if pantry_ing.lower() in recipe_ingredients_lower:
                    matched_count += 1
            
            # 60% Match Logic
            if valid_pantry_ingredients and (matched_count / len(valid_pantry_ingredients)) >= 0.6:
                matching_recipes.append(full_details)

    return matching_recipes


def render():
    st.title("🧂 Pantry Mode - Multimodal Input")
    
    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    st.subheader("Add ingredients to your pantry and find recipes!")

    tab1, tab2, tab3 = st.tabs(["⌨️ Type Ingredients", "📷 Upload Photo", "🎙️ Voice Input"])

    with tab1:
        st.write("#### Add ingredients by typing")
        common_ingredients = ["Tomato", "Onion", "Garlic", "Chicken", "Paneer", "Milk", "Eggs", "Rice", "Pasta", "Flour", "Sugar", "Salt", "Pepper"]
        selected_typed_ingredients = st.multiselect(
            "Select common ingredients:", 
            options=common_ingredients + ["Other"],
            key="typed_common_ingredients"
        )
        
        custom_typed_ingredient = ""
        if "Other" in selected_typed_ingredients:
            custom_typed_ingredient = st.text_input("Enter custom ingredient:", key="typed_custom_ingredient")
        
        if st.button("Add Typed Ingredients to Pantry", use_container_width=True):
            ingredients_to_add = [ing for ing in selected_typed_ingredients if ing != "Other"]
            if custom_typed_ingredient:
                ingredients_to_add.extend([ing.strip() for ing in custom_typed_ingredient.split(',') if ing.strip()])
            
            for ing in ingredients_to_add:
                if ing.lower() not in [p.lower() for p in st.session_state.pantry]:
                    st.session_state.pantry.append(ing)
            st.rerun()

    with tab2:
        st.write("#### Upload a photo of your ingredients")
        uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "png", "jpeg"], key="photo_uploader")
        
        if uploaded_file and st.button("Identify & Add from Photo", use_container_width=True):
            identified_ingredients = analyze_image(uploaded_file)
            if identified_ingredients:
                st.info(f"Identified: {', '.join(identified_ingredients)}")
                for ing in identified_ingredients:
                    if ing.lower() not in [p.lower() for p in st.session_state.pantry]:
                        st.session_state.pantry.append(ing)
                st.rerun()
            else:
                st.warning("Could not identify ingredients from the photo.")

    with tab3:
        st.write("#### Add ingredients by voice")
        st.info("Click 'Start Recording' and speak the ingredients (e.g., 'add apple, banana, milk')")
        if st.button("Start Recording", use_container_width=True):
            voice_ingredients = speech_to_text_placeholder()
            if voice_ingredients:
                st.info(f"Transcribed: {', '.join(voice_ingredients)}")
                for ing in voice_ingredients:
                    if ing.lower() not in [p.lower() for p in st.session_state.pantry]:
                        st.session_state.pantry.append(ing)
                st.rerun()
            else:
                st.warning("Could not transcribe voice input.")

    st.markdown("---")
    st.subheader("Your Current Pantry:")
    if not st.session_state.pantry:
        st.info("Your pantry is empty. Add some items using the tabs above!")
    else:
        # Display as tags with remove button
        cols = st.columns(5) # More columns for a compact look
        for i, item in enumerate(st.session_state.pantry):
            with cols[i % 5]:
                if st.button(f"❌ {item}", key=f"remove_item_{i}"):
                    st.session_state.pantry.pop(i)
                    st.rerun()
        
    st.markdown("---")
    if st.button("Find Recipes from Pantry", use_container_width=True, type="primary"):
        if st.session_state.pantry:
            recipes = get_matches(st.session_state.pantry)
            if recipes:
                st.session_state.recommended_recipes = recipes
                st.session_state.page = "recommendations"
                st.rerun()
            else:
                st.warning("No recipes found matching your pantry items and dietary DNA.")
        else:
            st.warning("Your pantry is empty! Add some ingredients to find recipes.")
