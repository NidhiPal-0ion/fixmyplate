import streamlit as st
from api_client import RecipeDBClient

def render():
    st.title("🏡 Nostalgia Mode")
    
    if st.button("⬅️ Back to Command Center"):
        st.session_state.page = "command_center"
        st.rerun()

    st.subheader("Rediscover the taste of cherished memories.")

    taste_memories = [
        "Grandma's Cookies", "Rainy Day Pakoras", "Sunday Feast",
        "Birthday Cake", "Mom's Soup", "Holiday Dinner"
    ]

    cols = st.columns(3)
    for i, memory in enumerate(taste_memories):
        with cols[i % 3]:
            if st.button(memory, use_container_width=True, key=f"memory_{i}"):
                st.session_state.nostalgia_query = memory
                st.rerun()

    # Perform search if a query is set
    if "nostalgia_query" in st.session_state and st.session_state.nostalgia_query:
        query = st.session_state.nostalgia_query
        st.info(f"Searching for recipes that feel like '{query}'...")
        
        client = RecipeDBClient()
        filters = {"title": query, "limit": 5}
        
        with st.spinner(f"Revisiting the flavors of '{query}'..."):
            recipes = client.search_recipes(filters)

        # Clear query after search
        del st.session_state.nostalgia_query
        
        if recipes and "payload" in recipes and "data" in recipes["payload"]:
            st.session_state.recommended_recipes = recipes["payload"]["data"]
            st.session_state.page = "recommendations"
            st.rerun()
        else:
            st.warning(f"Couldn't find any recipes for '{query}'. Let's make a new memory!")
