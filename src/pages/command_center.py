import streamlit as st

def render():
    st.markdown("""
        <style>
            .card {
                background: linear-gradient(145deg, #1e1e1e, #111111);
                border-radius: 25px;
                padding: 2rem;
                text-align: center;
                transition: transform 0.2s, box-shadow 0.2s;
                box-shadow: 5px 5px 15px #0a0a0a, -5px -5px 15px #1c1c1c;
                height: 200px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                border: 2px solid #333;
            }
            .card:hover {
                transform: translateY(-5px);
                box-shadow: 10px 10px 20px #0a0a0a, -10px -10px 20px #1c1c1c;
            }
            .card-icon {
                font-size: 3rem;
            }
            .card-title {
                font-size: 1.5rem;
                font-weight: bold;
                color: #FF5733;
            }
            .hostel-mode-badge {
                background-color: #FF5733;
                color: white;
                padding: 5px 15px;
                border-radius: 20px;
                font-weight: bold;
                margin-left: 20px;
            }
        </style>
    """, unsafe_allow_html=True)

    st.title("Fix My Plate: Command Center")
    
    # Hostel Mode Toggle
    st.markdown("---")
    col_hostel_toggle, col_hostel_badge = st.columns([0.3, 0.7])
    with col_hostel_toggle:
        st.session_state.hostel_mode = st.toggle("Hostel Mode", key="hostel_toggle")
    with col_hostel_badge:
        if st.session_state.hostel_mode:
            st.markdown('<span class="hostel-mode-badge">Hostel Mode Active 🚀</span>', unsafe_allow_html=True)
    st.markdown("---")

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="card"><span class="card-icon">📷</span><p class="card-title">Image-to-Recipe</p></div>', unsafe_allow_html=True)
        if st.button("Go to Image Mode", use_container_width=True, key="btn_image"):
            st.session_state.page = "image_mode"
            st.rerun()

    with col2:
        st.markdown('<div class="card"><span class="card-icon">🔎</span><p class="card-title">Search</p></div>', unsafe_allow_html=True)
        if st.button("Go to Search", use_container_width=True, key="btn_search"):
            st.session_state.page = "search"
            st.rerun()
            
    with col3:
        st.markdown('<div class="card"><span class="card-icon">🧂</span><p class="card-title">Pantry Mode</p></div>', unsafe_allow_html=True)
        if st.button("Go to Pantry", use_container_width=True, key="btn_pantry"):
            st.session_state.page = "pantry"
            st.rerun()

    st.write("") # Spacer

    col4, col5 = st.columns(2)

    with col4:
        st.markdown('<div class="card"><span class="card-icon">🎬</span><p class="card-title">Movie Dish</p></div>', unsafe_allow_html=True)
        if st.button("Go to Movie Dish", use_container_width=True, key="btn_movie"):
            st.session_state.page = "movie_dish"
            st.rerun()

    with col5:
        st.markdown('<div class="card"><span class="card-icon">🏡</span><p class="card-title">Nostalgia Mode</p></div>', unsafe_allow_html=True)
        if st.button("Go to Nostalgia", use_container_width=True, key="btn_nostalgia"):
            st.session_state.page = "nostalgia"
            st.rerun()