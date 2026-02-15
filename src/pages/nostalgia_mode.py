import streamlit as st
from api_client import RecipeDBClient
import time # For simulating delays

DIETARY_EXCLUSIONS = {
    "Jain": ['onion', 'garlic', 'potato', 'carrot', 'radish', 'ginger', 'beetroot', 'tapioca', 'yam'],
    "Vegan": ['meat', 'poultry', 'fish', 'seafood', 'dairy', 'eggs', 'honey'],
    "Gluten-Free": ['wheat', 'barley', 'rye', 'oats', 'malt', 'semolina', 'couscous'],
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
            custom_diet = user_dna.get("diet_custom", "").lower()
            if "no meat" in custom_diet or "vegetarian" in custom_diet:
                exclusions.extend([item.lower() for item in DIETARY_EXCLUSIONS["Vegetarian"]])
            if "no gluten" in custom_diet:
                exclusions.extend([item.lower() for item in DIETARY_EXCLUSIONS["Gluten-Free"]])
            
    return list(set(exclusions))

def extract_taste_keywords(user_text):
    """
    Placeholder NLP function to extract keywords from user's memory description.
    In a real application, this would use a more sophisticated NLP model.
    """
    taste_keywords = ["smoky", "tangy", "sweet", "earthy", "spicy", "sour", "bitter", "umami"]
    ingredient_keywords = ["chicken", "potato", "tamarind", "onion", "garlic", "cheese", "curry", "rice", "pasta", "lentil"]
    
    extracted_keywords = []
    text_lower = user_text.lower()
    
    for kw_list in [taste_keywords, ingredient_keywords]:
        for kw in kw_list:
            if kw in text_lower:
                extracted_keywords.append(kw)
    
    # Add keywords from the description directly if they seem relevant (simple heuristic)
    common_food_words = ["grandma", "mom", "childhood", "home", "comfort", "traditional", "classic", "old", "vintage"]
    for word in text_lower.split():
        if word in common_food_words and word not in extracted_keywords:
            extracted_keywords.append(word)

    return list(set(extracted_keywords))

def speech_to_text_placeholder_nostalgia():
    """Placeholder for speech-to-text."""
    st.info("Simulating voice input... say 'My grandma used to make a spicy chicken curry.'")
    time.sleep(2)
    return "My grandma used to make a spicy chicken curry." # Placeholder result

def render():
    st.title("🏡 Nostalgia Mode")
    
    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    st.markdown("""
        <style>
            .memory-box {
                border: 3px solid #D4AF37; /* Soft Gold Border */
                border-radius: 10px;
                padding: 20px;
                margin-bottom: 20px;
                background-color: #1a1a1a;
            }
            .memory-card {
                border: 2px solid #D4AF37; /* Soft Gold Border for cards */
                border-radius: 20px;
                padding: 15px;
                margin-bottom: 15px;
                background-color: #222222;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.4);
            }
            .safe-version-tag {
                background-color: #FF5733;
                color: white;
                padding: 4px 8px;
                border-radius: 10px;
                font-size: 0.8em;
                margin-left: 10px;
            }
            .warning-red {
                color: red;
                font-weight: bold;
            }
        </style>
    """, unsafe_allow_html=True)


    st.subheader("Tap into your culinary memories.")

    input_tab1, input_tab2 = st.tabs(["📝 Write a Memory", "🎙️ Speak Your Heart"])

    user_memory_text = ""
    with input_tab1:
        st.markdown('<div class="memory-box">', unsafe_allow_html=True)
        user_memory_text = st.text_area(
            'Describe a taste, a memory, or a dish your grandparents made...',
            value=st.session_state.get('nostalgia_text_input', ''),
            height=150,
            key="nostalgia_text_input"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        if st.button("Unearth Memory (Text)", use_container_width=True, key="unearth_text_btn"):
            if user_memory_text:
                st.session_state.nostalgia_query = user_memory_text
                st.rerun()
            else:
                st.warning("Please describe your memory first.")

    with input_tab2:
        st.markdown('<div class="memory-box">', unsafe_allow_html=True)
        st.write("Click the button to record your culinary memory.")
        if st.button("Start Recording", use_container_width=True, key="start_recording_btn"):
            spoken_text = speech_to_text_placeholder_nostalgia()
            if spoken_text:
                st.info(f"Transcribed: '{spoken_text}'")
                st.session_state.nostalgia_query = spoken_text
                st.rerun()
            else:
                st.warning("Could not transcribe audio.")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")

    if "nostalgia_query" in st.session_state and st.session_state.nostalgia_query:
        query = st.session_state.nostalgia_query
        st.toast('Searching through the archives...')
        
        extracted_keywords = extract_taste_keywords(query)
        client = RecipeDBClient()
        exclude_items = get_dietary_exclusions()

        search_filters = {
            "title": " ".join(extracted_keywords) if extracted_keywords else query, # Use keywords or full query
            "excludeIngredients": ",".join(exclude_items),
            "limit": 10
        }
        
        with st.spinner(f"Dusting off old recipes for '{query}'..."):
            raw_recipes = client.search_nostalgic_recipes(
                keywords=extracted_keywords, 
                exclude_ingredients=exclude_items
            )
            
        st.session_state.nostalgia_results = []
        if raw_recipes and "payload" in raw_recipes and "data" in raw_recipes["payload"]:
            for basic_recipe in raw_recipes["payload"]["data"]:
                recipe_id = basic_recipe.get("Recipe_id")
                if not recipe_id:
                    continue
                
                full_details = client.get_recipe_details(recipe_id)
                if not full_details or "ingredients" not in full_details:
                    continue

                recipe_ingredients_lower = [ing.get("ingredient", "").lower() for ing in full_details.get("ingredients", [])]
                conflicting_ingredients = [ing for ing in recipe_ingredients_lower if ing in exclude_items]
                
                match_description = f"This recipe was found because it contains keywords like {', '.join(extracted_keywords)}. "
                if not conflicting_ingredients:
                    match_description += "It perfectly matches your dietary preferences."
                else:
                    match_description += f"<p class='warning-red'>Note: This recipe originally contains '{', '.join(conflicting_ingredients)}', which conflicts with your DNA. You'll need to prepare a 'Safe Version' by substituting these ingredients.</p>"
                
                full_details["match_description"] = match_description
                full_details["is_safe_version"] = bool(conflicting_ingredients)
                
                st.session_state.nostalgia_results.append(full_details)

        del st.session_state.nostalgia_query # Clear query to prevent re-search on rerun
        st.rerun() # Rerun to display results


    if "nostalgia_results" in st.session_state and st.session_state.nostalgia_results:
        st.subheader("Recipes from the Archives:")
        for details in st.session_state.nostalgia_results:
            recipe_data = details["recipe"]
            
            with st.container(border=True):
                st.markdown('<div class="memory-card">', unsafe_allow_html=True)
                st.image(recipe_data.get("img_url", "https://via.placeholder.com/400x400.png?text=No+Image"), use_column_width=True)
                st.markdown(f"### {recipe_data.get('Recipe_title', 'Untitled Recipe')}")
                if details.get("is_safe_version"):
                    st.markdown('<span class="safe-version-tag">🧬 DNA Safe Version</span>', unsafe_allow_html=True)
                st.markdown(f"<p>{details.get('match_description', '')}</p>", unsafe_allow_html=True)
                
                if st.button(f"View Recipe Details", key=f"nostalgia_view_{recipe_data.get('Recipe_id')}"):
                    st.session_state.selected_recipe_id = recipe_data.get('Recipe_id')
                    st.session_state.page = "recipe_view"
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)
    else:
        if "nostalgia_query" not in st.session_state: # Only show this if not in an active search
            st.info("Describe a memory to unearth classic recipes!")