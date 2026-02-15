import streamlit as st

def render():
    st.title("Build Your Dietary DNA")
    st.subheader("Personalize your culinary experience. Don't worry, you can change this later.")
    st.markdown("---")

    with st.form("onboarding_form", clear_on_submit=False): # Keep form values on rerun for "Other" logic
        # Dietary Preference with 'Others' logic
        st.markdown("<h4 style='color:#FF5733;'>1. What's your primary dietary preference?</h4>", unsafe_allow_html=True)
        diet_options = [
            "Standard", "Vegetarian", "Vegan", "Jain", "Halal", "Kosher", 
            "Keto", "Paleo", "Gluten-Free", "High-Protein", "Low-Carb", 
            "Pescatarian", "Other"
        ]
        # Use session state to manage index for pills to retain selection after rerun
        current_diet_selection = st.session_state.get('onboarding_selected_diet', 'Standard')
        if current_diet_selection not in diet_options: # Handle cases where custom input was saved
            if st.session_state.user_dna.get("diet_custom"):
                current_diet_selection = "Other"
            else:
                current_diet_selection = "Standard"

        selected_diet = st.pills(
            "Select one:", 
            options=diet_options, 
            key="diet_pills",
            index=diet_options.index(current_diet_selection)
        )
        st.session_state.onboarding_selected_diet = selected_diet # Persist selection

        custom_diet = ""
        if selected_diet == "Other":
            custom_diet = st.text_input(
                "Please specify your dietary preference:",
                value=st.session_state.user_dna.get("diet_custom", ""),
                key="custom_diet_input"
            )

        # Allergies with 'Others' logic
        st.markdown("<h4 style='color:#FF5733;'>2. Any allergies or aversions?</h4>", unsafe_allow_html=True)
        allergy_options = [
            "Peanuts", "Tree Nuts", "Dairy", "Gluten", "Soy", "Shellfish", 
            "Eggs", "Sesame", "Other"
        ]
        
        # Ensure default value for multiselect is a list of known options or 'Other'
        current_allergies = st.session_state.user_dna.get("allergies", [])
        if st.session_state.user_dna.get("allergies_custom"):
            if "Other" not in current_allergies:
                current_allergies.append("Other")

        selected_allergies = st.multiselect(
            "Select all that apply:", 
            options=allergy_options, 
            default=[a for a in current_allergies if a in allergy_options], # Filter out custom allergies not in options
            key="allergy_multiselect"
        )
        
        custom_allergies = ""
        if "Other" in selected_allergies:
            custom_allergies = st.text_input(
                "Please specify other allergies (comma-separated):",
                value=st.session_state.user_dna.get("allergies_custom", ""),
                key="custom_allergies_input"
            )

        # Cooking Skill Level
        st.markdown("<h4 style='color:#FF5733;'>3. What's your cooking skill level?</h4>", unsafe_allow_html=True)
        skill_options = ["Beginner", "Intermediate", "Advanced", "Professional"]
        skill_level = st.radio(
            "Select your skill level:", 
            options=skill_options, 
            index=skill_options.index(st.session_state.user_dna.get("skill", "Intermediate")),
            key="skill_radio", 
            horizontal=True
        )

        # Kitchen Setup
        st.markdown("<h4 style='color:#FF5733;'>4. What's your kitchen setup like?</h4>", unsafe_allow_html=True)
        setup_options = ["Full Kitchen", "Basic Stove", "Microwave", "Hostel", "Other"]
        # Manage setup selection state
        current_setup_selection = st.session_state.get('onboarding_selected_setup', 'Full Kitchen')
        if current_setup_selection not in setup_options:
            if st.session_state.user_dna.get("setup_custom"):
                current_setup_selection = "Other"
            else:
                current_setup_selection = "Full Kitchen"
        selected_setup = st.radio(
            "Select your setup:", 
            options=setup_options, 
            index=setup_options.index(current_setup_selection),
            key="setup_radio", 
            horizontal=True
        )
        st.session_state.onboarding_selected_setup = selected_setup # Persist selection
        
        custom_setup = ""
        if selected_setup == "Other":
            custom_setup = st.text_input(
                "Please specify your kitchen setup:",
                value=st.session_state.user_dna.get("setup_custom", ""),
                key="custom_setup_input"
            )

        st.markdown("---")
        submitted = st.form_submit_button("Save DNA & Enter Fix My Plate")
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
            st.session_state.page = "command_center"
            st.rerun()
