import streamlit as st

def render():
    st.title("🎬 Movie & Novel Dishes")

    # Back button
    if st.button("Back to Command Center", key="movie_dish_back"):
        st.session_state.step = "command_center"
        st.rerun()

    st.subheader("Recreate Iconic Dishes from Fiction!")

    popular_titles = [
        "Ratatouille (Movie)",
        "Harry Potter (Series)",
        "Chef (Movie)",
        "Friends (TV Show)",
        "Lord of the Rings (Books/Movies)",
        "Game of Thrones (TV Show)",
        "Charlie and the Chocolate Factory (Book/Movie)",
        "The Bear (TV Show)",
        "Pulp Fiction (Movie)",
        "Babette's Feast (Movie)"
    ]

    st.markdown("#### Choose a popular fictional title:")
    
    # Arrange buttons in columns for better layout
    cols = st.columns(3)
    for i, title in enumerate(popular_titles):
        with cols[i % 3]: # Distribute buttons across columns
            if st.button(title, key=f"title_btn_{i}", use_container_width=True):
                st.session_state.movie_dish_query = title
                st.session_state.show_custom_movie_input = False # Hide custom input if a preset is chosen
                st.info(f"Searching for recipes inspired by: **{title}**")
                # In a real app, this would trigger an API call or search
                # For now, just display the query
                # st.session_state.step = "recommendations"
                # st.rerun()

    st.markdown("---")
    st.markdown("#### Or, specify your own!")

    if st.button("Other Movie / Novel", key="other_movie_btn"):
        st.session_state.show_custom_movie_input = True
        st.session_state.movie_dish_query = "" # Clear previous selection

    if st.session_state.get("show_custom_movie_input", False):
        custom_movie_title = st.text_input(
            "Enter the movie or novel title:",
            value=st.session_state.get("movie_dish_query_custom", ""),
            key="custom_movie_input"
        )
        if st.button("Search Custom Dish", key="search_custom_movie_btn"):
            if custom_movie_title:
                st.session_state.movie_dish_query = custom_movie_title
                st.session_state.movie_dish_query_custom = custom_movie_title # Persist custom input
                st.info(f"Searching for recipes inspired by: **{custom_movie_title}**")
                # Trigger API call/search here
                # st.session_state.step = "recommendations"
                # st.rerun()
            else:
                st.warning("Please enter a movie or novel title.")

    # Display current query if any
    if st.session_state.get("movie_dish_query"):
        st.markdown(f"---")
        st.write(f"Current selection/search: **{st.session_state.movie_dish_query}**")
        st.warning("Recipe search for fictional dishes not implemented yet.")