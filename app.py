from pathlib import Path

import streamlit as st

from auth import get_hr_credentials, verify_password
from data_manager import ensure_data_storage


st.set_page_config(
    page_title="Employee Burnout Prediction and Prevention",
    page_icon=":material/monitor_heart:",
    layout="wide",
    initial_sidebar_state="expanded",
)

ensure_data_storage()

base_dir = Path(__file__).resolve().parent
css_path = base_dir / "assets" / "styles.css"
if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )

st.session_state.setdefault("authenticated", False)
st.session_state.setdefault("hr_username", "")


def render_login():
    left, right = st.columns([1.1, 0.9], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            """
            <div class="login-hero">
                <div class="login-eyebrow">EMPLOYEE WELLBEING · HR PORTAL</div>
                <h1>Build a healthier workplace, one conversation at a time.</h1>
                <p>
                    A thoughtful workspace for recording wellbeing surveys,
                    understanding reported concerns and coordinating supportive
                    follow-up.
                </p>
                <div class="login-pill">Private HR workspace</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="login-note">
                <strong>Support, not diagnosis</strong><br>
                Survey scores are experimental indicators. Use them to guide
                supportive conversations, never as a medical diagnosis or a
                basis for punitive employment decisions.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(":material/lock: **Secure HR access**")
        st.markdown(
            """
            <div class="login-heading">
                <div class="login-eyebrow">SECURE ACCESS</div>
                <h2>Welcome back</h2>
                <p>Sign in with your HR account to continue.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("hr_login"):
            username = st.text_input("HR username", placeholder="Enter your username")
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
            )
            submitted = st.form_submit_button(
                "Sign in",
                icon=":material/login:",
                type="primary",
            )

        with st.container(border=True):
            st.markdown("**Demo login**")
            st.code("Username: demo.hr\nPassword: demo123", language=None)

        if submitted:
            configured_username, password_hash = get_hr_credentials()
            if not password_hash:
                st.error(
                    "HR authentication is not configured. Set the displayed "
                    "environment variables or add an `[hr]` section with "
                    "`username` and `password_hash` to your Streamlit secrets."
                )
            elif username.strip() != configured_username:
                st.error("Incorrect username or password.")
            elif verify_password(password, password_hash):
                st.session_state["authenticated"] = True
                st.session_state["hr_username"] = configured_username
                st.rerun()
            else:
                st.error("Incorrect username or password.")

        st.caption(
            ":material/verified_user: Access is limited to authenticated HR users."
        )


if not st.session_state["authenticated"]:
    render_login()
else:
    with st.sidebar:
        st.markdown("### Employee wellbeing")
        st.caption(f"Signed in as **{st.session_state['hr_username']}**")
        if st.button(
            "Logout",
            icon=":material/logout:",
            type="secondary",
        ):
            st.session_state["authenticated"] = False
            st.session_state["hr_username"] = ""
            st.rerun()

    dashboard = st.Page(
        "app_pages/dashboard.py",
        title="HR dashboard",
        icon=":material/dashboard:",
        default=True,
    )
    employees = st.Page(
        "app_pages/employees.py",
        title="Employee management",
        icon=":material/group:",
    )
    survey = st.Page(
        "app_pages/survey.py",
        title="Wellbeing survey",
        icon=":material/assignment:",
    )
    assessment = st.Page(
        "app_pages/assessment.py",
        title="Assessment report",
        icon=":material/analytics:",
    )
    actions = st.Page(
        "app_pages/actions.py",
        title="Prevention actions",
        icon=":material/task_alt:",
    )
    analytics = st.Page(
        "app_pages/analytics.py",
        title="Analytics",
        icon=":material/monitoring:",
    )

    navigation = st.navigation(
        [dashboard, employees, survey, assessment, actions, analytics],
        position="sidebar",
    )
    navigation.run()
