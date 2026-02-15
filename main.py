import streamlit as st
import time
import re
import json # For printing JSON responses
import random # For simulating API failures and broader searches

# --- Global CSS Styling (Dark Mode Aesthetic) ---
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&family=Montserrat:wght@400;700&display=swap');

        /* Global Theme */
        html, body, [data-testid="stAppViewContainer"] > .main, .stApp {
            font-family: 'Roboto', sans-serif;
            background-color: #000000 !important; /* Pure Black Background */
            color: #FFFFFF !important; /* Pure White Text */
        }
        
        /* Ensure all text is white */
        * {
            color: #FFFFFF;
        }

        /* Target Streamlit's internal elements that render text */
        .stTextInput label, .stTextArea label, .stMultiSelect label, 
        .stRadio div[data-testid="stForm"] > label, .stForm .stRadio > label,
        .stMultiSelect div[data-testid="stMultiselect"] > label,
        .stPills div[data-testid="stForm"] > label, .stForm .stPills > label,
        .stCheckbox span {
            color: #FFFFFF !important;
            font-weight: bold;
        }
        /* Fix specific instances of text */
        .stMarkdown p { /* Generic markdown paragraphs */
            color: #FFFFFF !important;
        }
        .stSelectbox div[data-baseweb="select"] span { /* Text in selectbox */
            color: #FFFFFF !important;
        }
        
        /* Input fields */
        .stTextInput input, .stTextArea textarea, .stMultiSelect div[data-baseweb="select"] {
            background-color: #333333 !important;
            color: #FFFFFF !important;
            border: 1px solid #FF4B4B !important; /* Red-Orange border */
            border-radius: 8px;
            padding: 10px;
        }
        .stTextInput input:focus, .stTextArea textarea:focus, .stMultiSelect div[data-baseweb="select"]:focus {
            border-color: #FF4B4B !important;
            box-shadow: 0 0 0 0.2rem rgba(255, 75, 75, 0.25);
        }

        /* Multiselect options */
        .stMultiSelect > div > div:first-child {
            background-color: #333333 !important;
            border: 1px solid #FF4B4B !important;
            border-radius: 8px;
            color: #FFFFFF !important;
        }
        .stMultiSelect div[data-baseweb="tag"] {
            background-color: #FF4B4B !important; /* Selected items */
            color: #FFFFFF !important;
            border-radius: 5px;
        }
        .stMultiSelect > div > div[data-baseweb="popover"] {
            background-color: #1a1a1a !important; /* Dropdown background */
        }
        .stMultiSelect div[role="option"] {
            color: #FFFFFF !important; /* Options text */
        }
        .stMultiSelect div[aria-selected="true"] {
             background-color: #FF4B4B !important;
        }

        /* Radio buttons / Pills */
        .stRadio > div[role="radiogroup"] > label,
        .stPills > div[role="radiogroup"] > label {
            background-color: #333333 !important;
            color: #FFFFFF !important;
            border: 1px solid #FF4B4B !important;
            border-radius: 20px;
            padding: 8px 15px;
            margin: 5px;
            transition: background-color 0.2s;
        }
        .stRadio > div[role="radiogroup"] > label:has(input:checked),
        .stPills > div[role="radiogroup"] > label:has(input:checked) {
            background-color: #FF4B4B !important; /* Active state */
            color: #FFFFFF !important;
            border-color: #FF4B4B !important;
        }
        .stRadio > div[role="radiogroup"] label span,
        .stPills > div[role="radiogroup"] label span { /* For the radio dot/pill circle */
            color: #FFFFFF !important;
        }
        
        /* Buttons */
        div.stButton > button {
            background-color: #FF4B4B !important; /* Vibrant Red-Orange */
            color: #FFFFFF !important;
            border-radius: 25px;
            border: none;
            font-weight: bold;
            box-shadow: 0 4px 10px rgba(255, 75, 75, 0.3);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        div.stButton > button:hover {
            transform: translateY(-2px);
            background-color: #E63F3F !important;
            box-shadow: 0 6px 15px rgba(255, 75, 75, 0.4);
        }

        /* Containers (for cards) */
        [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlock"] { 
            background-color: #000000;
        }

        .st-emotion-cache-1r6slb0, .st-emotion-cache-17x392h { /* st.container styling */
            background-color: #1a1a1a !important; /* Darker grey for card background */
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.5);
            padding: 20px;
            margin-bottom: 20px;
            border: 1px solid #333333; /* Subtle border */
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
            color: #FFFFFF !important;
            font-weight: bold;
        }
        .stTabs [data-baseweb="tab-list"] button {
            background-color: #333333 !important;
            border-radius: 8px 8px 0 0;
            color: #FFFFFF !important;
        }
        .stTabs [data-baseweb="tab-list"] button:hover {
            background-color: #444444 !important;
        }
        .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
            background-color: #FF4B4B !important;
            color: #FFFFFF !important;
            border-bottom-color: #FF4B4B !important;
        }
        .stTabs [data-baseweb="tab-panel"] {
            background-color: #1a1a1a !important;
            border-radius: 0 0 8px 8px;
            padding: 20px;
        }

        /* Headers */
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Montserrat', sans-serif;
            color: #FFFFFF !important;
            font-weight: 700;
        }
        
        /* Info/Warning/Success blocks */
        .stAlert {
            background-color: #1a1a1a;
            color: #FFFFFF;
            border-radius: 8px;
            border: 1px solid #FF4B4B;
        }
        .stAlert [data-testid="stMarkdownContainer"] p {
             color: #FFFFFF !important;
        }
        .stAlert div[data-testid="stMarkdownContainer"] strong {
            color: #FF4B4B !important; /* For bold text inside alerts */
        }

        /* Custom card for command center */
        .command-card {
            background-color: #1a1a1a;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.5);
            padding: 25px;
            text-align: center;
            transition: transform 0.2s, box-shadow 0.2s;
            height: 200px; /* Fixed height */
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            border: 2px solid #333333;
        }
        .command-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
            border-color: #FF4B4B;
        }
        .command-card-icon {
            font-size: 3.5rem;
            color: #FF4B4B;
            margin-bottom: 10px;
        }
        .command-card-title {
            font-size: 1.4rem;
            font-weight: bold;
            color: #FFFFFF;
        }
        /* Recipe cards */
        .recipe-card {
            background-color: #1a1a1a;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.5);
            padding: 15px;
            margin-bottom: 15px;
            border: 1px solid #333333;
        }
        .recipe-card-title {
            color: #FF4B4B !important;
            font-size: 1.3em;
            margin-bottom: 5px;
        }
        .recipe-card-image {
            border-radius: 10px;
            width: 100%;
            height: 180px;
            object-fit: cover;
            margin-bottom: 10px;
        }
        .missing-ingredient-tag {
            background-color: #FF4B4B; /* Use accent color for missing */
            color: #FFFFFF;
            padding: 4px 8px;
            border-radius: 5px;
            font-size: 0.8em;
            margin-right: 5px;
            margin-bottom: 5px;
            display: inline-block;
        }
        .present-ingredient-tag {
            background-color: #007000; /* Darker green for contrast */
            color: #FFFFFF;
            padding: 4px 8px;
            border-radius: 5px;
            font-size: 0.8em;
            margin-right: 5px;
            margin-bottom: 5px;
            display: inline-block;
        }
        .stImage > img {
            border-radius: 10px;
        }
    </style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "page" not in st.session_state:
    st.session_state.page = "auth"
if "page_history" not in st.session_state:
    st.session_state.page_history = []
if "user_dna" not in st.session_state:
    st.session_state.user_dna = {}
if "pantry" not in st.session_state:
    st.session_state.pantry = []
if "recommended_recipes" not in st.session_state:
    st.session_state.recommended_recipes = []
if "selected_recipe_id" not in st.session_state:
    st.session_state.selected_recipe_id = None
if "ingredient_to_substitute" not in st.session_state:
    st.session_state.ingredient_to_substitute = None
if "nostalgia_query" not in st.session_state:
    st.session_state.nostalgia_query = None
if "debug_mode" not in st.session_state:
    st.session_state.debug_mode = False
if "recommendations_processed_query" not in st.session_state:
    st.session_state.recommendations_processed_query = None


# --- Navigation Helper ---
def navigate_to(page_name):
    st.session_state.page_history.append(st.session_state.page) # Always append current page to history before navigating
    st.session_state.page = page_name
    st.rerun()

def navigate_back():
    if st.session_state.page_history:
        st.session_state.page = st.session_state.page_history.pop()
    else:
        st.session_state.page = "command_center" # Default back to command center if no history
    st.rerun()


# --- Helper for Dietary Exclusions ---
DIETARY_EXCLUSIONS = {
    "Jain": ['onion', 'garlic', 'potato', 'carrot', 'radish', 'ginger', 'beetroot', 'tapioca', 'yam'],
    "Vegan": ['meat', 'poultry', 'fish', 'seafood', 'dairy', 'eggs', 'honey'],
    "Gluten-Free": ['wheat', 'barley', 'rye', 'oats', 'malt', 'semolina', 'couscous'],
    "Peanuts": ['peanut', 'peanut butter', 'peanut oil'], 
    "Tree Nuts": ['almond', 'walnut', 'cashew', 'pecan', 'pistachio', 'hazelnut'], 
}

def get_dietary_exclusions():
    exclusions = []
    user_dna = st.session_state.get("user_dna", {})
    if user_dna:
        # Add explicit allergies from user selection
        for allergy in user_dna.get("allergies", []):
            if allergy in DIETARY_EXCLUSIONS:
                exclusions.extend([item.lower() for item in DIETARY_EXCLUSIONS[allergy]])
            else: 
                exclusions.append(allergy.lower())
        
        # Add custom allergies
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


# --- Mock API Client (FoodEngine) ---
class FoodEngine: 
    def __init__(self, debug_mode=False):
        self.debug_mode = debug_mode
        self.base_url = "https://mock-recipedb-api.foodoscope.com" 
        self.flavordb_base_url = "https://mock-flavordb-api.foodoscope.com"
        self.headers = {"Authorization": "Bearer YOUR_FOODOSCOPE_API_KEY"} 

    def _get_all_mock_recipes_data(self):
        return [
            {"Recipe_id": "101", "Recipe_title": "Spicy Lentil Curry", "img_url": "https://images.unsplash.com/photo-1598514981144-b0a370e51381?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTF8fGNoaWNrZW4lMjBjdXJyeXxlbnwwfHwwfHx8MA%3D%3D", "Region": "Indian", "ingredients": [{"ingredient":"lentils"}, {"ingredient":"tomato"}, {"ingredient":"ginger"}, {"ingredient":"chili"}, {"ingredient":"onion"}, {"ingredient":"garlic"}], "Calories": "350", "Protein (g)": "18", "Carbohydrate, by difference (g)": "45", "Total lipid (fat) (g)": "8", "Processes": "1. Sauté onion and garlic until fragrant. || 2. Add red lentils, turmeric, cumin, and chili powder. Stir well. || 3. Pour in vegetable broth and diced tomatoes. Bring to a boil, then reduce heat and simmer for 20-25 minutes until lentils are tender. || 4. Season with salt and pepper. Garnish with fresh coriander.", "prep_time": "15 mins", "cook_time": "30 mins", "servings": "4"},
            {"Recipe_id": "102", "Recipe_title": "Classic Ratatouille", "img_url": "https://images.unsplash.com/photo-1627993358052-a6e5b1b1c3e3?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8cmF0YXRvdWlsbGV8ZW52MHx8MHx8fDA%3D", "Region": "French", "ingredients": [{"ingredient":"zucchini"}, {"ingredient":"eggplant"}, {"ingredient":"tomato"}, {"ingredient":"bell pepper"}, {"ingredient":"onion"}, {"ingredient":"garlic"}], "Calories": "200", "Protein (g)": "7", "Carbohydrate, by difference (g)": "25", "Total lipid (fat) (g)": "10", "Processes": "1. Slice vegetables thinly (zucchini, eggplant, tomatoes, bell pepper, onion). || 2. Arrange in a spiral pattern in a round baking dish. || 3. Drizzle with olive oil, sprinkle with herbs de provence, minced garlic, salt, and pepper. || 4. Bake at 375°F (190°C) for 45 minutes until vegetables are tender.", "prep_time": "20 mins", "cook_time": "45 mins", "servings": "6"},
            {"Recipe_id": "103", "Recipe_title": "Grandma's Chicken Noodle Soup", "img_url": "https://images.unsplash.com/photo-1596701777262-e6e2f1e6b3b2?w=600&auto=format&fit=fit&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8N3x8Y2hpY2tlbiUyMHNvdXB8ZW53MHx8MHx8fDA%3D", "Region": "American", "ingredients": [{"ingredient":"chicken"}, {"ingredient":"carrot"}, {"ingredient":"celery"}, {"ingredient":"noodle"}, {"ingredient":"parsley"}, {"ingredient":"onion"}], "Calories": "300", "Protein (g)": "25", "Carbohydrate, by difference (g)": "30", "Total lipid (fat) (g)": "12", "Processes": "1. Place chicken, chopped carrots, celery, and onion in a large pot. Cover with water and bring to a boil. || 2. Reduce heat and simmer for 30 minutes, skimming any foam. Remove chicken, shred, and return to pot. || 3. Add egg noodles and cook until tender. Season with salt, pepper, and fresh parsley.", "prep_time": "15 mins", "cook_time": "45 mins", "servings": "6"},
            {"Recipe_id": "104", "Recipe_title": "Tofu & Broccoli Stir-fry", "img_url": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTR8fHRvZnUlMjBzdGlyZnJ5fGVufDB8fDB8fHww", "Region": "Asian", "ingredients": [{"ingredient":"tofu"}, {"ingredient":"broccoli"}, {"ingredient":"soy sauce"}, {"ingredient":"bell pepper"}], "Calories": "280", "Protein (g)": "20", "Carbohydrate, by difference (g)": "30", "Total lipid (fat) (g)": "15", "Processes": "1. Press tofu and cut into cubes. Fry until golden brown. || 2. Sauté chopped broccoli and bell pepper in the same pan. || 3. Return tofu to the pan, add soy sauce, and stir to combine. Serve immediately over rice.", "prep_time": "10 mins", "cook_time": "20 mins", "servings": "2"},
            {"Recipe_id": "105", "Recipe_title": "Pasta with Tomato & Basil", "img_url": "https://images.unsplash.com/photo-1551187440-c75c59f0f98e?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTZ8fHBhc3RhJTIwZGlzaHxlbnwwfHwwfHx8MA%3D%3D", "Region": "Italian", "ingredients": [{"ingredient":"pasta"}, {"ingredient":"tomato sauce"}, {"ingredient":"basil"}], "Calories": "400", "Protein (g)": "15", "Carbohydrate, by difference (g)": "55", "Total lipid (fat) (g)": "12", "Processes": "1. Cook pasta according to package directions. || 2. Heat tomato sauce in a saucepan. || 3. Drain pasta and toss with warm tomato sauce and fresh basil.", "prep_time": "10 mins", "cook_time": "15 mins", "servings": "4"},
            {"Recipe_id": "106", "Recipe_title": "Hearty Beef Stew", "img_url": "https://images.unsplash.com/photo-1582103590529-1b3c8f8d5b1b?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTh8fGNvbWZvcnQlMjBmb29kfGVufDB8fDB8fHww", "Region": "European", "ingredients": [{"ingredient":"beef"}, {"ingredient":"potato"}, {"ingredient":"carrot"}], "Calories": "500", "Protein (g)": "35", "Carbohydrate, by difference (g)": "40", "Total lipid (fat) (g)": "20", "Processes": "1. Brown beef cubes in oil. || 2. Add chopped potatoes, carrots, and onions. || 3. Pour in beef broth, season, and simmer until meat and vegetables are tender."},
            {"Recipe_id": "107", "Recipe_title": "Sweet Potato Fries", "img_url": "https://images.unsplash.com/photo-1626082894170-c75c59f0f98e?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTd8fHN3ZWV0JTIwcG90YXRvJTIwZnJpZXN8ZW53MHx8MHx8fDA%3D", "Region": "American", "ingredients": [{"ingredient":"sweet potato"}, {"ingredient":"salt"}, {"ingredient":"oil"}], "Calories": "200", "Protein (g)": "3", "Carbohydrate, by difference (g)": "30", "Total lipid (fat) (g)": "8", "Processes": "1. Preheat oven to 400°F (200°C). || 2. Slice sweet potatoes into fries. || 3. Toss with olive oil and salt. || 4. Bake for 20-25 minutes, flipping halfway, until crispy."},
            {"Recipe_id": "108", "Recipe_title": "Peanut Noodle Salad", "img_url": "https://images.unsplash.com/photo-1502301192534-aac4204d60e6?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8cGVhbnV0JTIwbm9vZGxlJTIwc2FsYWR8ZW53MHx8MHx8fDA%3D", "Region": "Thai", "ingredients": [{"ingredient":"noodles"}, {"ingredient":"peanut butter"}, {"ingredient":"soy sauce"}, {"ingredient":"vegetables"}], "Calories": "450", "Protein (g)": "15", "Carbohydrate, by difference (g)": "50", "Total lipid (fat) (g)": "20", "Processes": "1. Cook noodles. || 2. Whisk together peanut butter, soy sauce, and a little water for sauce. || 3. Toss cooked noodles with sauce and mixed vegetables."},
             {"Recipe_id": "109", "Recipe_title": "Roasted Root Vegetable Medley", "img_url": "https://images.unsplash.com/photo-1519183060100-3486e9e5f5f0?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8cm9hc3RlZCUyMHZlZ2V0YWJsZXN8ZW53MHx8MHx8fDA%3D", "Region": "Mediterranean", "ingredients": [{"ingredient":"zucchini"}, {"ingredient":"carrot"}, {"ingredient":"bell pepper"}, {"ingredient":"olive oil"}], "Calories": "150", "Protein (g)": "4", "Carbohydrate, by difference (g)": "15", "Total lipid (fat) (g)": "8", "Processes": "1. Preheat oven to 400°F (200°C). || 2. Chop vegetables. || 3. Toss with olive oil, salt, and pepper. || 4. Roast for 20-25 minutes until tender-crisp."},
            {"Recipe_id": "110", "Recipe_title": "Smoked Paprika Chicken", "img_url": "https://images.unsplash.com/photo-1529692236687-f2771239c36d?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTB8fHNtb2tlZCUyMGNoaWNrZW58ZW53MHx8MHx8fDA%3D", "Region": "Spanish", "ingredients": [{"ingredient":"chicken"}, {"ingredient":"smoked paprika"}, {"ingredient":"garlic"}, {"ingredient":"lemon"}], "Calories": "400", "Protein (g)": "40", "Carbohydrate, by difference (g)": "5", "Total lipid (fat) (g)": "25", "Processes": "1. Season chicken with smoked paprika, salt, pepper, and minced garlic. || 2. Squeeze lemon juice over chicken. || 3. Bake or grill until cooked through and juices run clear."},
            {"Recipe_id": "111", "Recipe_title": "Mango Pickle Curry", "img_url": "https://images.unsplash.com/photo-1601053738590-7c152a2f8c5c?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8bWFuZ28lMjBwaWNrY2xlJTIwY3Vycnl8ZW53MHx8MHx8fDA%3D", "Region": "Indian", "ingredients": [{"ingredient":"mango"}, {"ingredient":"pickle spice"}, {"ingredient":"curry leaves"}], "Calories": "300", "Protein (g)": "5", "Carbohydrate, by difference (g)": "35", "Total lipid (fat) (g)": "15", "Processes": "1. Sauté mustard seeds and curry leaves. || 2. Add chopped unripe mango and pickle spice blend. || 3. Cook until mango softens and flavors meld. Serve with rice.", "prep_time": "15 mins", "cook_time": "25 mins", "servings": "4"},
            {"Recipe_id": "112", "Recipe_title": "TANGY Lemon Chicken", "img_url": "https://images.unsplash.com/photo-1596701777262-e6e2f1e6b3b2?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8N3x8Y2hpY2tlbiUyMHNvdXB8ZW53MHx8MHx8fDA%3D", "Region": "Mediterranean", "ingredients": [{"ingredient":"chicken"}, {"ingredient":"lemon"}, {"ingredient":"oregano"}], "Calories": "350", "Protein (g)": "30", "Carbohydrate, by difference (g)": "10", "Total lipid (fat) (g)": "20", "Processes": "1. Marinate chicken in lemon and oregano. || 2. Bake or grill."},
            {"Recipe_id": "113", "Recipe_title": "SWEET Potato Pie", "img_url": "https://images.unsplash.com/photo-1583091931669-79a61b369c76?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NXx8c3dlZXQlMjBwb3RhdG8lMjBwaWV8ZW53MHx8MHx8fDA%3D", "Region": "Southern US", "ingredients": [{"ingredient":"sweet potato"}, {"ingredient":"sugar"}, {"ingredient":"cinnamon"}], "Calories": "400", "Protein (g)": "5", "Carbohydrate, by difference (g)": "60", "Total lipid (fat) (g)": "15", "Processes": "1. Bake sweet potatoes. || 2. Mash with sugar and spices. || 3. Bake in pie crust."},
            {"Recipe_id": "114", "Recipe_title": "EARTHY Mushroom Risotto", "img_url": "https://images.unsplash.com/photo-1612450893345-d3e2d2d0b5b1?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8cmlzb3R0byUyMG11c2hyb29tfGVufDB8fDB8fHww", "Region": "Italian", "ingredients": [{"ingredient":"rice"}, {"ingredient":"mushroom"}, {"ingredient":"parmesan"}], "Calories": "380", "Protein (g)": "12", "Carbohydrate, by difference (g)": "50", "Total lipid (fat) (g)": "15", "Processes": "1. Sauté mushrooms. || 2. Cook rice with broth. || 3. Stir in parmesan."},
            {"Recipe_id": "115", "Recipe_title": "Smoked Fish Tacos", "img_url": "https://images.unsplash.com/photo-1616715690371-d6a0a0b6d2e0?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8c21va2VkJTIwdGFjb3N8ZW53MHx8MHx8fDA%3D", "Region": "Mexican", "ingredients": [{"ingredient":"fish"}, {"ingredient":"smoked paprika"}, {"ingredient":"tortilla"}], "Calories": "380", "Protein (g)": "25", "Carbohydrate, by difference (g)": "30", "Total lipid (fat) (g)": "18", "Processes": "1. Smoke fish. || 2. Prepare toppings. || 3. Assemble tacos."},

        ]

    def _get_fallback_mock_recipes(self):
        return [
            {"Recipe_id": "F01", "Recipe_title": "Classic Fallback Pasta", "img_url": "https://images.unsplash.com/photo-1551187440-c75c59f0f98e?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTZ8fHBhc3RhJTIwZGlzaHxlbnwwfHwwfHx8MA%3D%3D", "Region": "Italian", "ingredients": [{"ingredient":"pasta"}, {"ingredient":"tomato"}, {"ingredient":"basil"}], "Calories": "400", "Protein (g)": "15", "Carbohydrate, by difference (g)": "55", "Total lipid (fat) (g)": "12", "Processes": "1. Boil water. || 2. Cook pasta. || 3. Add sauce and serve."},
            {"Recipe_id": "F02", "Recipe_title": "Grandma's Fallback Dal", "img_url": "https://images.unsplash.com/photo-1668482613945-8f6731d6d538?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8ZGFsfGVufDB8fDB8fHww", "Region": "Indian", "ingredients": [{"ingredient":"lentils"}, {"ingredient":"ginger"}, {"ingredient":"garlic"}], "Calories": "300", "Protein (g)": "18", "Carbohydrate, by difference (g)": "40", "Total lipid (fat) (g)": "7", "Processes": "1. Soak lentils. || 2. Cook with spices. || 3. Temper with oil."},
            {"Recipe_id": "F03", "Recipe_title": "Movie-style Popcorn", "img_url": "https://images.unsplash.com/photo-1574041121018-9c60dfd02a5f?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NHx8cG9wY29ybnxlbnwwfHwwfHx8MA%3D%3D", "Region": "American", "ingredients": [{"ingredient":"corn kernel"}, {"ingredient":"butter"}, {"ingredient":"salt"}], "Calories": "150", "Protein (g)": "3", "Carbohydrate, by difference (g)": "20", "Total lipid (fat) (g)": "7", "Processes": "1. Heat oil. || 2. Add kernels. || 3. Pop and season."},
        ]

    def _get_fallback_mock_recipe_details(self, recipe_id):
        fallbacks = self._get_fallback_mock_recipes()
        for recipe in fallbacks:
            if recipe["Recipe_id"] == recipe_id:
                recipe_details = {"recipe": recipe, "ingredients": recipe["ingredients"]}
                recipe_details["recipe"]["prep_time"] = "5 mins"
                recipe_details["recipe"]["cook_time"] = "10 mins"
                recipe_details["recipe"]["servings"] = "2"
                recipe_details["recipe"]["Processes"] = "1. Follow basic steps. || 2. Enjoy your meal!"
                recipe_details["recipe"]["Protein (g)"] = recipe.get("Protein (g)", "5")
                recipe_details["recipe"]["Carbohydrate, by difference (g)"] = recipe.get("Carbohydrate, by difference (g)", "20")
                recipe_details["recipe"]["Total lipid (fat) (g)"] = recipe.get("Total lipid (fat) (g)", "5")
                recipe_details["recipe"]["Calories"] = recipe.get("Calories", "150")
                return recipe_details
        return { # Generic fallback if ID not in fallbacks
            "recipe": {"Recipe_title": f"Fallback Recipe {recipe_id}", "img_url": "https://images.unsplash.com/photo-1512621776951-a573902a76af?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8OHx8ZmFsbGJhY2slMjBmb29kfGVufDB8fDB8fHww", "Region": "Fallback", "Calories": "100", "Protein (g)": "2", "Carbohydrate, by difference (g)": "20", "Total lipid (fat) (g)": "1", "Processes": "1. Mix ingredients. || 2. Cook. || 3. Enjoy!", "prep_time": "5 mins", "cook_time": "10 mins", "servings": "1"}, 
            "ingredients": [{"ingredient":"fallback item 1", "ingredient_Phrase": "Fallback Item 1"}, {"ingredient":"fallback item 2", "ingredient_Phrase": "Fallback Item 2"}]
        }


    def _get_mock_substitutes_data(self, ingredient_name):
        mock_substitutes = {
            "onion": {"data": [{"ingredient": "asafoetida (hing)", "comment": "Adds a savory, umami flavor, common in Jain cooking."}, {"ingredient": "chives", "comment": "Milder, onion-like flavor. Not a root."}, {"ingredient": "garlic powder", "comment": "For non-Jain, concentrated flavor."}]},
            "garlic": {"data": [{"ingredient": "asafoetida (hing)", "comment": "Mimics garlic/onion flavor in Jain dishes."}, {"ingredient": "garlic chives", "comment": "Fresh, mild garlic flavor. Not a root."}, {"ingredient": "garlic powder", "comment": "For non-Jain, convenient, less pungent."}]},
            "potato": {"data": [{"ingredient": "raw banana", "comment": "Similar texture when cooked, especially in curries."}, {"ingredient": "yam (purple/white)", "comment": "Different flavor, but starchy and filling."}, {"ingredient": "plantain", "comment": "Starchy and can be used in similar ways."}]},
            "dairy": {"data": [{"ingredient": "almond milk", "comment": "Plant-based alternative."}, {"ingredient": "coconut cream", "comment": "Rich, creamy texture."}]},
            "paneer": {"data": [{"ingredient": "tofu", "comment": "Similar texture and protein. Requires pressing."}, {"ingredient": "halloumi", "comment": "Salty and firm, great for grilling or frying."}]},
            "chicken": {"data": [{"ingredient": "tofu", "comment": "Versatile plant-based protein, absorbs flavors well."}, {"ingredient":"cauliflower", "comment": "Good for texture in stir-fries and curries."}]},
        }
        return mock_substitutes.get(ingredient_name.lower(), {"data": []})


    def _get_mock_data_for_type(self, mock_data_type, params):
        """Helper to get appropriate mock data based on type."""
        if mock_data_type == "recipes":
            return {"payload": {"data": self._get_all_mock_recipes_data_filtered(params)}}
        elif mock_data_type == "details":
            return self._get_mock_recipe_details_data(params.get('recipe_id'))
        elif mock_data_type == "substitutes":
            return self._get_mock_substitutes_data(params.get('food_pair'))
        return {"payload": {"data": []}} # Default empty


    def safe_api_call(self, api_name, endpoint, params=None, mock_data_type="recipes"):
        # In a real app, this would perform the actual requests.get
        # For mock, we simulate.
        
        # Simulate API call status and potential failure
        simulated_api_success = random.random() > 0.1 # 90% success rate
        
        if simulated_api_success:
            mock_response_data = self._get_mock_data_for_type(mock_data_type, params)
            
            # Check if actual mock data is empty (no relevant recipes found)
            # This is different from API failure
            if mock_data_type == "recipes" and (not mock_response_data.get("payload") or not mock_response_data["payload"].get("data")):
                st.warning(f"Mock API for {api_name} returned 0 relevant results. Showing fallback recipes.")
                mock_response_data = {"payload": {"data": self._get_fallback_mock_recipes()}}
            elif mock_data_type == "details" and not mock_response_data:
                st.warning(f"Mock API for {api_name} could not find details for ID. Showing fallback details.")
                mock_response_data = self._get_fallback_mock_recipe_details(params.get('recipe_id'))
            
            self._print_debug_info(api_name, endpoint, params, mock_response_data)
            st.toast('🚀 API Connected!', icon="✅")
            return mock_response_data

        else: # Simulated API failure
            st.error(f"Mock API for {api_name} failed! Showing fallback data for resilience.")
            fallback_data = self._get_mock_data_for_type(mock_data_type, params=params if mock_data_type != "details" else {'recipe_id': params.get('recipe_id')}) # Pass relevant params for details fallback
            
            # If fallback itself is empty (e.g. for substitutes)
            if not fallback_data and mock_data_type == "substitutes":
                return {"data": []}
            if not fallback_data and mock_data_type == "recipes":
                return {"payload": {"data": self._get_fallback_mock_recipes()}}
            if not fallback_data and mock_data_type == "details":
                return self._get_fallback_mock_recipe_details(params.get('recipe_id'))

            return fallback_data


    def get_recipe_details(self, recipe_id):
        return self.safe_api_call("RecipeDB Details", f"{self.base_url}/search-recipe/{recipe_id}", {'recipe_id': recipe_id}, mock_data_type="details")

    def search_recipes(self, filters=None):
        return self.safe_api_call("RecipeDB Search", f"{self.base_url}/recipebyingredient/by-ingredients-categories-title", filters, mock_data_type="recipes")

    def search_by_movie_theme(self, movie_name, dish_name=None, broader_search_on_fail=False):
        search_term = ""
        if dish_name:
            search_term = dish_name
        elif movie_name:
            search_term = movie_name

        filters = {"title": search_term, "limit": 10}
        
        results = self.search_recipes(filters)

        # Smart Search Logic: Broader search if specific dish/movie search yields nothing
        if (not results or not results.get("payload") or not results["payload"].get("data")) and broader_search_on_fail and movie_name:
            print(f"DEBUG: Broader search for movie theme '{movie_name}' (initial search for '{search_term}' failed)")
            # Try a very broad search based on just the movie name or common themes if specific dish failed
            broader_filters = {"title": movie_name, "limit": 10}
            results = self.search_recipes(broader_filters) 
            
        return results


    def search_nostalgic_recipes(self, keywords_list=None):
        search_term = ""
        if keywords_list:
            mapped_keywords = []
            for kw in keywords_list:
                # Direct mapping for specific tags
                if kw == "smoky": mapped_keywords.append("smoked")
                elif kw == "tangy": mapped_keywords.append("lemon") 
                elif kw == "sweet": mapped_keywords.append("sugar")
                elif kw == "earthy": mapped_keywords.append("mushroom") 
                elif kw == "spicy": mapped_keywords.append("chili")
                elif kw == "sour": mapped_keywords.append("lemon")
                elif kw == "umami": mapped_keywords.append("mushroom")
                elif kw == "roasted": mapped_keywords.append("roasted") 
                elif kw == "traditional": mapped_keywords.append("traditional") 
                elif kw == "classic": mapped_keywords.append("classic") 
                else: mapped_keywords.append(kw) 
            search_term = " ".join(mapped_keywords)
            
        filters = {"title": search_term, "limit": 10} 
        
        results = self.search_recipes(filters)
        return results

    def get_substitutes(self, ingredient):
        return self.safe_api_call("FlavorDB Substitutes", f"{self.flavordb_base_url}/food/by-alias", {"food_pair": ingredient}, mock_data_type="substitutes")


# --- Page Functions ---

def auth_page():
    st.title("Welcome to Fix My Plate!")
    st.subheader("Sign In or Create an Account to begin your culinary journey.")

    signup_tab, login_tab = st.tabs(["Sign Up", "Login"])

    with signup_tab:
        st.markdown("**Create a New Account**")
        st.text_input("Email", key="signup_email_auth")
        st.text_input("Password", type="password", key="signup_password_auth")
        if st.button("Create Account", key="create_account_btn_auth", use_container_width=True, type="primary"):
            navigate_to("onboarding")

    with login_tab:
        st.markdown("**Login to Your Account**")
        st.text_input("Email", key="login_email_auth")
        st.text_input("Password", type="password", key="login_password_auth")
        if st.button("Login", key="login_btn_auth", use_container_width=True, type="primary"):
            st.session_state.page = "onboarding"
            st.rerun()

def onboarding_page():
    st.title("🍽️ Your Dietary DNA")
    st.subheader("Tell us about your preferences to personalize your recipes.")
    st.markdown("---")

    with st.form("onboarding_form", clear_on_submit=False):
        # Dietary Preference
        st.markdown("#### <span style='color:#FF4B4B;'>1. Dietary Preference:</span>", unsafe_allow_html=True)
        diet_options = [
            "Standard", "Vegetarian", "Vegan", "Jain", "Halal", "Kosher",
            "Keto", "Paleo", "Gluten-Free", "High-Protein", "Low-Carb",
            "Pescatarian", "Other"
        ]
        selected_diet = st.radio("Select one:", options=diet_options, key="diet_pills_onboard", horizontal=True)
        
        custom_diet = ""
        if selected_diet == "Other":
            custom_diet = st.text_input(
                "Specify your diet:",
                value=st.session_state.user_dna.get("diet_custom", ""),
                key="custom_diet_input_onboard"
            )

        # Allergies
        st.markdown("#### <span style='color:#FF4B4B;'>2. Allergies:</span>", unsafe_allow_html=True)
        allergy_options = [
            "Peanuts", "Tree Nuts", "Dairy", "Gluten", "Soy", "Shellfish",
            "Eggs", "Sesame", "Other"
        ]
        selected_allergies = st.multiselect(
            "Select all that apply:", 
            options=allergy_options, 
            default=st.session_state.user_dna.get("allergies", []),
            key="allergy_multiselect_onboard"
        )
        
        custom_allergies = ""
        if "Other" in selected_allergies:
            custom_allergies = st.text_input(
                "Specify other allergies (comma-separated):",
                value=st.session_state.user_dna.get("allergies_custom", ""),
                key="custom_allergies_input_onboard"
            )

        # Cooking Skill
        st.markdown("#### <span style='color:#FF4B4B;'>3. Cooking Skill:</span>", unsafe_allow_html=True)
        skill_options = ["Beginner", "Intermediate", "Advanced", "Professional"]
        skill_level = st.radio(
            "Select your skill level:", 
            options=skill_options, 
            index=skill_options.index(st.session_state.user_dna.get("skill", "Intermediate")),
            key="skill_radio_onboard", 
            horizontal=True
        )

        # Kitchen Setup
        st.markdown("#### <span style='color:#FF4B4B;'>4. Kitchen Setup:</span>", unsafe_allow_html=True)
        setup_options = ["Full Kitchen", "Basic Stove", "Microwave", "Hostel", "Other"]
        selected_setup = st.radio(
            "Select your setup:", 
            options=setup_options, 
            index=setup_options.index(st.session_state.user_dna.get("setup", "Full Kitchen")),
            key="setup_radio_onboard", 
            horizontal=True
        )
        
        custom_setup = ""
        if selected_setup == "Other":
            custom_setup = st.text_input(
                "Specify your kitchen setup:",
                value=st.session_state.user_dna.get("setup_custom", ""),
                key="custom_setup_input_onboard"
            )

        st.markdown("---")
        submitted = st.form_submit_button("Save DNA & Enter Fix My Plate", type="primary")
        if submitted:
            final_diet = custom_diet if selected_diet == "Other" else selected_diet
            
            final_allergies_list = [a for a in selected_allergies if a != "Other"]
            if custom_allergies:
                final_allergies_list.extend([a.strip() for a in custom_allergies.split(",") if a.strip()])

            final_setup = custom_setup if selected_setup == "Other" else selected_setup

            st.session_state.user_dna = {
                "diet": final_diet,
                "diet_custom": custom_diet,
                "allergies": final_allergies_list,
                "allergies_custom": custom_allergies,
                "skill": skill_level,
                "setup": final_setup,
                "setup_custom": custom_setup
            }
            st.success("Your Dietary DNA is set! Welcome aboard.")
            navigate_to("command_center")

def command_center_page():
    st.title("🌟 Fix My Plate: Command Center")
    st.markdown("### <span style='color:#FFFFFF;'>Choose your culinary adventure:</span>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True) # Spacer

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="command-card"><span class="command-card-icon">🎬</span><p class="command-card-title">Movie Mode</p></div>', unsafe_allow_html=True)
        if st.button("Go to Movie Mode", use_container_width=True, key="btn_movie_mode_cc"):
            navigate_to("movie_mode")

    with col2:
        st.markdown('<div class="command-card"><span class="command-card-icon">🧂</span><p class="command-card-title">Pantry Mode</p></div>', unsafe_allow_html=True)
        if st.button("Go to Pantry Mode", use_container_width=True, key="btn_pantry_mode_cc"):
            navigate_to("pantry_mode")
            
    with col3:
        st.markdown('<div class="command-card"><span class="command-card-icon">🏡</span><p class="command-card-title">Nostalgia Mode</p></div>', unsafe_allow_html=True)
        if st.button("Go to Nostalgia Mode", use_container_width=True, key="btn_nostalgia_mode_cc"):
            navigate_to("nostalgia_mode")

def movie_mode_page():
    st.title("🎬 Movie & Novel Dishes")
    if st.button("⬅️ Back"):
        navigate_back()

    st.subheader("Discover recipes inspired by your favorite fictional worlds!")

    movie_name = st.text_input("Enter Movie/Series/Novel Name (Mandatory, e.g., Ratatouille):", key="movie_name_input_movie")
    dish_name = st.text_input("Enter a Specific Dish Name (Optional, e.g., Remy's Ratatouille):", key="dish_name_input_movie")

    if st.button("Find Recipes", use_container_width=True, type="primary"):
        if not movie_name:
            st.warning("Please enter a Movie/Series/Novel Name to find recipes.")
        else:
            client = FoodEngine(debug_mode=st.session_state.debug_mode)
            
            with st.spinner(f"Searching for culinary inspirations from '{movie_name}'..."):
                recipes = client.search_by_movie_theme(
                    movie_name=movie_name,
                    dish_name=dish_name,
                    broader_search_on_fail=True # Enable broader search for movie mode
                )

            st.session_state.recommended_recipes = recipes["payload"]["data"] if recipes and "payload" in recipes else []
            st.session_state.recommendations_processed_query = None # Reset processed query for recommendations page
            navigate_to("recommendations_page")

def pantry_mode_page():
    st.title("🧂 Pantry Mode - Multimodal Input")
    if st.button("⬅️ Back"):
        navigate_back()

    st.subheader("Add ingredients to your pantry and find recipes!")

    tab1, tab2, tab3 = st.tabs(["⌨️ Type Ingredients", "📷 Upload Photo", "🎙️ Voice Input"])

    with tab1:
        st.markdown("#### **Type Ingredients:**", unsafe_allow_html=True)
        common_ingredients = ["Tomato", "Onion", "Garlic", "Chicken", "Paneer", "Milk", "Eggs", "Rice", "Pasta", "Flour", "Sugar", "Salt", "Pepper"]
        selected_typed_ingredients = st.multiselect(
            "Select common ingredients you have:", 
            options=common_ingredients + ["Other"],
            key="typed_common_ingredients_pantry"
        )
        
        custom_typed_ingredient = ""
        if "Other" in selected_typed_ingredients:
            custom_typed_ingredient = st.text_input("Enter custom ingredient (comma-separated):", key="typed_custom_ingredient_pantry")
        
        if st.button("Add Typed Ingredients", use_container_width=True, type="primary", key="add_typed_btn"):
            ingredients_to_add = [ing.strip() for ing in selected_typed_ingredients if ing != "Other"]
            if custom_typed_ingredient:
                ingredients_to_add.extend([ing.strip() for ing in custom_typed_ingredient.split(',') if ing.strip()])
            
            for ing in ingredients_to_add:
                if ing.lower() not in [p.lower() for p in st.session_state.pantry]:
                    st.session_state.pantry.append(ing)
            st.rerun()

    with tab2:
        st.markdown("#### **Upload Photo:**", unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "png", "jpeg"], key="photo_uploader_pantry")
        
        def analyze_image(file):
            st.info("Simulating AI vision model: Identifying ingredients... (e.g., Returns 'Tomato', 'Onion', 'Bell Pepper')")
            time.sleep(1.5) # 1.5 second spinner
            # Basic mock based on file content, in real app, send to an actual model
            if file and "tomato" in file.name.lower(): return ["tomato", "onion", "bell pepper"]
            if file and "chicken" in file.name.lower(): return ["chicken breast", "broccoli"]
            return ["flour", "sugar", "egg"] # Default mock
            
        if uploaded_file and st.button("Identify & Add from Photo", use_container_width=True, type="primary", key="add_photo_btn"):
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
        st.markdown("#### **Voice Input:**", unsafe_allow_html=True)
        st.write("Click 'Start Recording' and speak the ingredients you have.")
        
        def speech_to_text_placeholder():
            st.info("Simulating speech-to-text: 'add apple, banana, milk'")
            time.sleep(1.5) # 1.5 second spinner
            return ["apple", "banana", "milk"] # Mock result

        if st.button("Start Recording", use_container_width=True, type="primary", key="add_voice_btn"):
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
    st.markdown("### <span style='color:#FFFFFF;'>Your Current Pantry:</span>", unsafe_allow_html=True)
    if not st.session_state.pantry:
        st.info("Your pantry is empty. Add some items!")
    else:
        cols = st.columns(5)
        for i, item in enumerate(st.session_state.pantry):
            with cols[i % 5]:
                if st.button(f"❌ {item}", key=f"remove_item_pantry_{i}", use_container_width=True, type="secondary"): # Use secondary for remove buttons
                    st.session_state.pantry.pop(i)
                    st.rerun()
        
    st.markdown("---")
    if st.button("Find Recipes from Pantry", use_container_width=True, type="primary", key="find_recipes_from_pantry_btn"):
        if st.session_state.pantry:
            client = FoodEngine(debug_mode=st.session_state.debug_mode)
            
            valid_pantry_ingredients = [ing.lower() for ing in st.session_state.pantry]
            
            if not valid_pantry_ingredients:
                st.warning("Your pantry has no valid ingredients for search.")
                st.session_state.recommended_recipes = []
            else:
                filters = {
                    "includeIngredients": ",".join(valid_pantry_ingredients),
                    "limit": 50 # Fetch more to allow for client-side filtering and sorting
                }
                
                with st.spinner("Finding recipes matching your pantry..."):
                    raw_recipes = client.search_recipes(filters)

                processed_recipes_for_display = []
                if raw_recipes and "payload" in raw_recipes and "data" in raw_recipes["payload"]:
                    for basic_recipe in raw_recipes["payload"]["data"]:
                        # No need for get_recipe_details here if we already have ingredients in basic_recipe
                        # But if the basic_recipe doesn't contain all ingredients needed for match calculation
                        # we would need to call get_recipe_details. Assuming basic_recipe has ingredients field.
                        recipe_ingredients_lower = [ing["ingredient"].lower() for ing in basic_recipe.get("ingredients", [])]
                        
                        matched_count = 0
                        for pantry_ing in valid_pantry_ingredients:
                            if pantry_ing in recipe_ingredients_lower:
                                matched_count += 1
                        
                        if matched_count >= 1: # At least one ingredient must match
                            # Get full details for consistency in recommendations_page, and for DNA check
                            full_details = client.get_recipe_details(basic_recipe.get("Recipe_id")) 
                            if full_details:
                                full_details["match_percentage"] = round((matched_count / len(valid_pantry_ingredients))*100) if valid_pantry_ingredients else 0
                                processed_recipes_for_display.append(full_details)
                
                # Sort by highest match percentage
                processed_recipes_for_display.sort(key=lambda x: x.get("match_percentage", 0), reverse=True)

                if processed_recipes_for_display:
                    st.session_state.recommended_recipes = processed_recipes_for_display
                    st.session_state.recommendations_processed_query = None # Reset for pantry search
                    navigate_to("recommendations_page")
                else:
                    st.warning("No recipes found matching your pantry items, or meeting the minimum match criteria.")
                    st.session_state.recommended_recipes = []
        else:
            st.warning("Your pantry is empty! Add some ingredients to find recipes.")


def nostalgia_mode_page():
    st.title("🏡 Nostalgia Mode")
    if st.button("⬅️ Back"):
        navigate_back()

    st.subheader("Unearth recipes that remind you of cherished memories.")

    input_tab1, input_tab2 = st.tabs(["📝 Write a Memory", "🎙️ Speak Your Heart"])

    user_memory_text = ""
    with input_tab1:
        st.markdown("#### **Describe your memory:**", unsafe_allow_html=True)
        user_memory_text = st.text_area(
            'Describe a taste, a memory, or a dish your grandparents made... (e.g., "Grandma\'s smoky eggplant curry")',
            value=st.session_state.get('nostalgia_text_input', ''),
            height=150,
            key="nostalgia_text_input_main"
        )
        if st.button("Unearth Memory (Text)", use_container_width=True, type="primary", key="unearth_text_btn_main"):
            if user_memory_text:
                st.session_state.nostalgia_query = user_memory_text
                navigate_to("recommendations_page") 
            else:
                st.warning("Please describe your memory first.")

    with input_tab2:
        st.markdown("#### **Speak your memory:**", unsafe_allow_html=True)
        st.write("Click 'Start Recording' and speak your culinary memory.")
        
        def speech_to_text_nostalgia():
            st.info("Simulating voice input: 'My grandma made a sweet mango pickle curry'")
            time.sleep(1.5) # 1.5 second spinner
            return "My grandma made a sweet mango pickle curry." # Mock result

        if st.button("Start Recording", use_container_width=True, type="primary", key="start_recording_btn_main"):
            spoken_text = speech_to_text_nostalgia()
            if spoken_text:
                st.info(f"Transcribed: '{spoken_text}'")
                st.session_state.nostalgia_query = spoken_text
                navigate_to("recommendations_page")
            else:
                st.warning("Could not transcribe audio input.")
    
    if st.session_state.get("nostalgia_query") and st.session_state.page == "nostalgia_mode": # Show current query if on this page
        st.markdown("---")
        st.info(f"Searching for recipes based on: '{st.session_state.nostalgia_query}'")


def recommendations_page():
    st.title("🍽️ Your Recipe Recommendations")
    if st.button("⬅️ Back"): 
        navigate_back()

    client = FoodEngine(debug_mode=st.session_state.debug_mode)
    user_dna_exclusions = get_dietary_exclusions()

    # --- Handle Nostalgia Mode Search if a query is pending ---
    if st.session_state.get("nostalgia_query") and st.session_state.get("recommendations_processed_query") != st.session_state.nostalgia_query:
        st.subheader(f"Recipes inspired by your memory: '{st.session_state.nostalgia_query}'")
        
        def extract_taste_keywords(user_text):
            taste_map = {"smoky": "smoked", "tangy": "lemon", "sweet": "sugar", "earthy": "mushroom", "spicy": "chili", "sour": "lemon", "umami": "mushroom", "roasted": "roasted", "traditional": "traditional", "classic": "classic"}
            ing_kws = ["chicken", "potato", "tamarind", "onion", "garlic", "mango", "pickle", "curry", "paneer", "lentil", "beef", "stew", "soup", "cookies", "cake"]
            extracted_kws = []
            text_lower = user_text.lower()
            
            for kw in taste_map: 
                if kw in text_lower:
                    mapped_kws_from_taste_map = taste_map[kw].split() 
                    extracted_kws.extend(mapped_kws_from_taste_map)
            for ing_kw in ing_kws:
                if ing_kw in text_lower:
                    extracted_kws.append(ing_kw)
            
            if "grandma" in text_lower or "traditional" in text_lower or "mom" in text_lower or "childhood" in text_lower or "classic" in text_lower: 
                extracted_kws.append("traditional")

            return list(set(extracted_kws))

        keywords = extract_taste_keywords(st.session_state.nostalgia_query)
        st.info(f"Searching for keywords: {', '.join(keywords)}")

        with st.spinner("Searching through the archives for your memory..."):
            raw_recipes = client.search_nostalgic_recipes(
                keywords_list=keywords, 
            )
            
        st.session_state.recommended_recipes = raw_recipes["payload"]["data"] if raw_recipes and "payload" in raw_recipes else []
        st.session_state.recommendations_processed_query = st.session_state.nostalgia_query # Mark as processed
        st.rerun() # Rerun to display results
    # --- End Nostalgia Mode Search ---

    recipes_to_display = st.session_state.get("recommended_recipes", [])
    
    # --- Dietary DNA Filtering (Post-API Call) ---
    original_recipe_count = len(recipes_to_display)
    filtered_out_due_to_dna = 0
    final_display_recipes = []

    for recipe_data in recipes_to_display:
        # Fetch full details to check ingredients against DNA
        full_details = client.get_recipe_details(recipe_data.get("Recipe_id"))
        
        if not full_details or "recipe" not in full_details or "ingredients" not in full_details:
            # Fallback if recipe details can't be fetched (e.g. invalid ID from search)
            continue
            
        recipe_ingredients_lower = [ing["ingredient"].lower() for ing in full_details["ingredients"]]
        
        conflicting_ingredients = [ing for ing in recipe_ingredients_lower if ing in user_dna_exclusions]
        
        if conflicting_ingredients:
            filtered_out_due_to_dna += 1
            full_details["dna_conflict"] = True
            full_details["conflicting_ingredients"] = conflicting_ingredients
            final_display_recipes.append(full_details) # Add to list, but will show warning
        else:
            full_details["dna_conflict"] = False 
            final_display_recipes.append(full_details)
            
    if original_recipe_count > 0 and filtered_out_due_to_dna > 0:
        st.warning(f"Found {original_recipe_count} recipes, but {filtered_out_due_to_dna} conflict with your Dietary DNA. Conflicting recipes are marked below.")
    elif original_recipe_count == 0: # If no initial results, or all were filtered out
         st.info("No recipes found for your current search criteria. Showing general recommendations.")
         final_display_recipes = [client.get_recipe_details(r["Recipe_id"]) for r in client._get_fallback_mock_recipes()]


    if not final_display_recipes:
        st.info("No recipes to display after applying all filters. Try a different search!")
        return
    
    st.subheader("Recipes tailored for you:")

    for full_details in final_display_recipes:
        recipe = full_details["recipe"]
        ingredients_data = full_details.get("ingredients", [])
        
        pantry_items_lower = [item.lower() for item in st.session_state.pantry]
        
        with st.container(): # Using general st.container, global CSS handles styling
            st.markdown('<div class="recipe-card">', unsafe_allow_html=True)
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(recipe.get("img_url", "https://images.unsplash.com/photo-1543353071-873f17a7a08f?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTR8fGxlbnRpbCUyMHNvdXB8ZW53MHx8MHx8fDA%3D"), caption="", use_column_width=True) # Fallback image
            
            with col2:
                st.markdown(f"<h3 class='recipe-card-title'>{recipe.get('Recipe_title', 'Untitled Recipe')}</h3>", unsafe_allow_html=True)
                st.write(f"**Cuisine:** {recipe.get('Region', 'N/A')} | **Calories:** {recipe.get('Calories', 'N/A')} kcal")
                
                # Display match percentage for Pantry Mode
                if full_details.get("match_percentage") is not None:
                    st.markdown(f"<p style='color:#FFFFFF; font-weight:bold;'>Pantry Match: {full_details['match_percentage']}%</p>", unsafe_allow_html=True)

                # Display ingredients with tags
                st.markdown("<p style='font-weight:bold;'>Ingredients:</p>", unsafe_allow_html=True)
                ing_display_str = ""
                missing_count = 0
                for ing in ingredients_data:
                    ing_name = ing["ingredient"].capitalize()
                    if ing["ingredient"].lower() in pantry_items_lower:
                        ing_display_str += f"<span class='present-ingredient-tag'>{ing_name}</span>"
                    else:
                        ing_display_str += f"<span class='missing-ingredient-tag'>{ing_name}</span>"
                        missing_count += 1
                st.markdown(ing_display_str, unsafe_allow_html=True)

                if missing_count > 0:
                    st.markdown(f"<p style='color:#FF4B4B; font-weight:bold;'>⚠️ You are missing {missing_count} ingredient(s).</p>", unsafe_allow_html=True)
                else:
                    st.success("You have all the ingredients!")
                
                if full_details.get("dna_conflict"):
                    st.markdown(f"<p style='color:#FF4B4B; font-weight:bold;'>🧬 Warning: Conflicts with your Dietary DNA: {', '.join([c.capitalize() for c in full_details['conflicting_ingredients']])}</p>", unsafe_allow_html=True)
                
                if full_details.get("match_description"): # From nostalgia_mode
                    st.markdown(f"<p style='font-size:0.9em;'>*{full_details['match_description']}*</p>", unsafe_allow_html=True)

                if st.button(f"View Recipe Details", key=f"view_{recipe.get('Recipe_id')}", use_container_width=True, type="primary"):
                    st.session_state.selected_recipe_id = recipe.get('Recipe_id')
                    navigate_to("recipe_view_page")
            st.markdown('</div>', unsafe_allow_html=True)


def recipe_view_page():
    st.title("📖 Recipe Details")
    if st.button("⬅️ Back to Recommendations"):
        navigate_to("recommendations_page")

    recipe_id = st.session_state.get("selected_recipe_id")
    if not recipe_id:
        st.error("No recipe selected. Please go back and select a recipe.")
        return

    client = FoodEngine(debug_mode=st.session_state.debug_mode)
    with st.spinner("Loading your recipe..."):
        details = client.get_recipe_details(recipe_id)

    if not details or "recipe" not in details:
        st.error("Could not load recipe details. The recipe might be unavailable.")
        return

    recipe = details["recipe"]
    ingredients = details.get("ingredients", [])
    
    st.header(recipe.get("Recipe_title", "Untitled Recipe"))
    st.image(recipe.get("img_url", "https://images.unsplash.com/photo-1543353071-873f17a7a08f?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTR8fGxlbnRpbCUyMHNvdXB8ZW53MHx8MHx8fDA%3D"), use_column_width=True) # Fallback image
    
    st.subheader("Nutrition Facts")
    nut_cols = st.columns(4)
    nut_cols[0].metric("Calories", f"{float(recipe.get('Calories', 0)):.0f} kcal")
    nut_cols[1].metric("Protein", f"{float(recipe.get('Protein (g)', 0)):.1f} g")
    nut_cols[2].metric("Carbs", f"{float(recipe.get('Carbohydrate, by difference (g)', 0)):.1f} g")
    nut_cols[3].metric("Fat", f"{float(recipe.get('Total lipid (fat) (g)', 0)):.1f} g")

    st.subheader("Ingredients")
    pantry_items = st.session_state.get("pantry", [])
    user_dna_exclusions = get_dietary_exclusions() # For Jain suggestion
    for ing in ingredients:
        ing_name = ing.get("ingredient", "unknown")
        ing_phrase = ing.get('ingredient_Phrase', ing_name.capitalize())
        
        display_col1, display_col2 = st.columns([0.8, 0.2])
        with display_col1:
            if ing_name.lower() in [p.lower() for p in pantry_items]:
                st.markdown(f"<span class='present-ingredient-tag'>{ing_phrase}</span>", unsafe_allow_html=True)
            elif ing_name.lower() in user_dna_exclusions and ('onion' in ing_name.lower() or 'garlic' in ing_name.lower() or 'potato' in ing_name.lower()):
                st.markdown(f"<span class='missing-ingredient-tag'>❌ {ing_phrase} (Jain/DNA Conflict!)</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='missing-ingredient-tag'>{ing_phrase}</span>", unsafe_allow_html=True)
        with display_col2:
            if ing_name.lower() not in [p.lower() for p in pantry_items] or ing_name.lower() in user_dna_exclusions: # Offer swap if missing or conflicting
                if st.button("Swap", key=f"swap_btn_view_{ing_name}", use_container_width=True, type="primary"):
                    st.session_state.ingredient_to_substitute = ing_name
                    navigate_to("substitution_page")

    st.subheader("Instructions")
    instructions_raw = recipe.get("Processes", "")
    instructions_steps = [step.strip() for step in instructions_raw.split("||") if step.strip()]
    if not instructions_steps:
        st.info("No detailed instructions available for this recipe.")
    else:
        steps_key = f"steps_completed_{recipe_id}"
        if steps_key not in st.session_state:
            st.session_state[steps_key] = [False] * len(instructions_steps)
        
        for i, step in enumerate(instructions_steps):
            col_chk, col_txt = st.columns([0.05, 0.95])
            with col_chk:
                is_done = st.checkbox("", value=st.session_state[steps_key][i], key=f"chk_step_{recipe_id}_{i}")
            with col_txt:
                st.markdown(f"**Step {i+1}:** {step}")
            
            if is_done != st.session_state[steps_key][i]:
                st.session_state[steps_key][i] = is_done
                st.rerun() 
        
        completed_count = sum(st.session_state[steps_key])
        total_steps = len(instructions_steps)
        progress = completed_count / total_steps if total_steps > 0 else 0
        st.progress(progress, text=f"**{completed_count} of {total_steps} steps done!**")


def substitution_page():
    st.title("🔄 Ingredient Substitution")
    if st.button("⬅️ Back"):
        navigate_back()

    ingredient_to_sub = st.session_state.get("ingredient_to_substitute", "")
    if not ingredient_to_sub:
        st.info("No ingredient specified for substitution. Please select one from a recipe.")
        return

    st.subheader(f"Finding alternatives for: **{ingredient_to_sub.capitalize()}**")

    MAIN_INGREDIENTS = ["chicken", "beef", "pork", "lamb", "fish", "paneer", "tofu", "shrimp"]
    JAIN_CONFLICT_ROOTS = ['onion', 'garlic', 'potato'] # For specific Jain suggestion

    client = FoodEngine(debug_mode=st.session_state.debug_mode)
    user_dna = st.session_state.get("user_dna", {})
    
    is_jain_user = (user_dna.get("diet") == "Jain")

    if ingredient_to_sub.lower() in MAIN_INGREDIENTS:
        st.markdown(f"**<h4 style='color:#FF4B4B;'>Main Ingredient Alert!</h4>** Instead of a direct substitute, how about exploring dishes with alternatives to {ingredient_to_sub.capitalize()}?", unsafe_allow_html=True)
        
        alt_search_term = ""
        if "chicken" in ingredient_to_sub.lower(): alt_search_term = "tofu"
        elif "paneer" in ingredient_to_sub.lower(): alt_search_term = "lentils"
        elif "beef" in ingredient_to_sub.lower(): alt_search_term = "mushrooms"
        else: alt_search_term = "vegetables" # Generic fallback for other meats
            
        filters = {"includeIngredients": alt_search_term, "limit": 3}
        with st.spinner(f"Searching for recipes featuring {alt_search_term}..."):
            recipes = client.search_recipes(filters)

        if recipes and "payload" in recipes and "data" in recipes["payload"]:
            st.write("Consider these alternative dish ideas:")
            for recipe in recipes["payload"]["data"]:
                st.markdown(f"<div class='recipe-card'>", unsafe_allow_html=True) # Reusing recipe-card style
                st.image(recipe.get("img_url", "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=600&auto=format&fit=crop&q=60&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTR8fHRvZnUlMjBzdGlyZnJ5fGVufDB8fDB8fHww"), width=100) # Fallback image
                st.markdown(f"<p class='recipe-card-title'>{recipe.get('Recipe_title', 'Untitled')}</p>", unsafe_allow_html=True)
                if st.button(f"View '{recipe.get('Recipe_title', 'Recipe')}'", key=f"view_alt_dish_{recipe.get('Recipe_id')}", use_container_width=True, type="primary"):
                    st.session_state.selected_recipe_id = recipe.get('Recipe_id')
                    navigate_to("recipe_view_page")
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.warning(f"Could not find similar dishes with {alt_search_term}.")

    elif is_jain_user and ingredient_to_sub.lower() in JAIN_CONFLICT_ROOTS:
        st.markdown(f"**<h4 style='color:#FF4B4B;'>Jain Compatibility Note!</h4>** You selected Jain diet, and '{ingredient_to_sub.capitalize()}' is a root vegetable. Here are some FlavorDB suggestions to maintain flavor without conflict:", unsafe_allow_html=True)
        # Specific FlavorDB call for Jain-friendly substitutes
        substitutes = client.get_substitutes(ingredient_to_sub) # Use FlavorDB for specific suggestion

        if substitutes and "data" in substitutes:
            st.write("Consider these flavor-compatible alternatives:")
            for sub in substitutes["data"][:3]:
                st.markdown(f"<p style='color:#FFFFFF; font-weight:bold;'>✅ {sub.get('ingredient', 'Unknown').capitalize()}</p>", unsafe_allow_html=True)
                st.markdown(f"<p style='color:#FFFFFF; font-size:0.9em;'>*Flavor Profile:* {sub.get('comment', 'Similar flavor notes to maintain dish integrity.')}</p>", unsafe_allow_html=True)
        else:
            st.warning(f"No specific FlavorDB suggestions for '{ingredient_to_sub}'. Consider using asafoetida (hing) as a garlic/onion substitute or ginger powder.")

    else:
        st.subheader("Flavor-based Molecular Matches")
        with st.spinner(f"Analyzing molecular matches for {ingredient_to_sub}..."):
            substitutes = client.get_substitutes(ingredient_to_sub)
        
        if substitutes and "data" in substitutes:
            st.write("Here are some flavor-compatible alternatives:")
            for sub in substitutes["data"][:3]:
                st.markdown(f"<p style='color:#FFFFFF; font-weight:bold;'>✅ {sub.get('ingredient', 'Unknown').capitalize()}</p>", unsafe_allow_html=True)
                st.markdown(f"<p style='color:#FFFFFF; font-size:0.9em;'>*Scientific Reason:* {sub.get('comment', 'Shares similar volatile compounds.')}</p>", unsafe_allow_html=True)
        else:
            st.warning(f"No direct molecular substitutes found for {ingredient_to_sub}.")
            
    if "ingredient_to_substitute" in st.session_state:
        del st.session_state.ingredient_to_substitute


# --- Main App Logic (Router) ---
page_router = {
    "auth": auth_page,
    "onboarding": onboarding_page,
    "command_center": command_center_page,
    "movie_mode": movie_mode_page,
    "pantry_mode": pantry_mode_page,
    "nostalgia_mode": nostalgia_mode_page,
    "recommendations_page": recommendations_page,
    "recipe_view_page": recipe_view_page,
    "substitution_page": substitution_page
}

# --- Main app execution ---
st.sidebar.title("App Settings")
st.sidebar.checkbox("Debug Mode", key="debug_mode")

current_page = st.session_state.get("page", "auth")
if current_page in page_router:
    page_router[current_page]()
else:
    st.error("Page not found!")
    if st.button("Go to Home"):
        navigate_to("auth")