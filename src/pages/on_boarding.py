import streamlit as st

def render():
    st.title("Welcome to Fix My Plate!")

    with st.form("onboarding_form"):
        st.header("Tell us about your Dietary DNA")

        # Dietary Preferences
        st.subheader("Dietary Preferences")
        diet_options = [
            "Vegetarian", "Vegan", "Keto", "Paleo", "Gluten-Free",
            "Dairy-Free", "Halal", "Kosher", "Jain", "Pescatarian"
        ]
        selected_diets = st.multiselect(
            "Select all that apply:",
            options=diet_options,
            key="selected_diets"
        )

        # Allergies (Open text input)
        st.subheader("Allergies / Aversions")
        allergies = st.text_input(
            "List any ingredients you are allergic to or dislike (comma-separated):",
            key="allergies"
        )

        # Cooking Skill Level
        st.subheader("Cooking Skill Level")
        skill_level = st.radio(
            "How would you describe your cooking skills?",
            options=["Beginner", "Intermediate", "Advanced"],
            key="skill_level"
        )

        # Goal (Open text input)
        st.subheader("What are your cooking goals?")
        goal = st.text_area(
            "e.g., 'Learn new cuisines', 'Cook healthier meals', 'Reduce food waste'",
            key="goal"
        )

        submitted = st.form_submit_button("Submit My DNA")

        if submitted:
            st.session_state.user_dna = {
                "dietary_preferences": selected_diets,
                "allergies": [a.strip() for a in allergies.split(",")] if allergies else [],
                "cooking_skill": skill_level,
                "cooking_goal": goal
            }
            st.success("Your Dietary DNA has been saved! Redirecting to Command Center...")
            st.session_state.step = "command_center"
            st.rerun()

    # No back button for onboarding as it's the starting page
