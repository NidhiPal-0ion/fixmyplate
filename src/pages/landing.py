import streamlit as st

def render():
    st.markdown("""
        <style>
            .hero-section {
                padding: 5rem 1rem;
                text-align: center;
                background: linear-gradient(135deg, #FF5733, #111111);
                border-radius: 25px;
                margin-bottom: 2rem;
            }
            .hero-title {
                font-size: 3.5rem;
                font-weight: 700;
                color: #FFFFFF;
                margin-bottom: 1rem;
            }
            .hero-subtitle {
                font-size: 1.2rem;
                color: #DDDDDD;
            }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="hero-section">
            <h1 class="hero-title">Fix My Plate</h1>
            <p class="hero-subtitle">Your personal AI chef. Turn your pantry into a culinary masterpiece.</p>
        </div>
    """, unsafe_allow_html=True)

    signup_tab, login_tab = st.tabs(["Sign Up", "Login"])

    with signup_tab:
        st.subheader("Create a New Account")
        st.text_input("Enter your email", key="signup_email")
        st.text_input("Choose a password", type="password", key="signup_password")
        if st.button("Create Account", key="create_account_btn"):
            # For demonstration, directly navigate to onboarding
            st.session_state.page = "onboarding"
            st.rerun()

    with login_tab:
        st.subheader("Login to Your Account")
        st.text_input("Email", key="login_email")
        st.text_input("Password", type="password", key="login_password")
        if st.button("Login", key="login_btn"):
            # For demonstration, directly navigate to command center
            st.session_state.page = "command_center"
            st.rerun()
