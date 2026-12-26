"""Authentication-aware dashboard wrapper."""

from pathlib import Path

import streamlit as st

from brand import PRIYA_AVATAR_PATH


CSS_PATH = Path(__file__).with_name("dashboard.css")


st.set_page_config(
    page_title="AI Interviewer",
    page_icon=str(Path(__file__).with_name("assets").joinpath("logo.svg")),
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _top_bar(authenticated: bool, demo_mode: bool) -> None:
    with st.container(key="dashboard-topbar"):
        brand_col, account_col, action_col = st.columns([1.7, 2.4, 1], gap="small")
        with brand_col:
            avatar_col, name_col = st.columns([0.35, 1], gap="small")
            with avatar_col:
                st.image(str(PRIYA_AVATAR_PATH), width=48)
            with name_col:
                st.markdown("**Priya**")
                st.caption("AI Interviewer")
        with account_col:
            if authenticated:
                st.caption("Signed in as")
                st.markdown(f"**{st.session_state.get('auth_email', '')}**")
            elif demo_mode:
                st.caption("Demo mode")
                st.markdown("**One-click practice**")
        with action_col:
            if authenticated:
                if st.button("Log out", icon=":material/logout:", width="stretch"):
                    for key in ("authenticated", "auth_email", "auth_name", "demo_mode"):
                        st.session_state.pop(key, None)
                    st.switch_page("login.py")
            elif demo_mode:
                if st.button("Exit demo", icon=":material/close:", width="stretch"):
                    st.session_state.pop("demo_mode", None)
                    st.switch_page("login.py")


def dashboard_page() -> None:
    demo_requested = st.query_params.get("demo") == "true"
    if demo_requested:
        st.session_state["demo_mode"] = True

    authenticated = bool(st.session_state.get("authenticated"))
    demo_mode = bool(st.session_state.get("demo_mode"))
    if not authenticated and not demo_mode:
        st.switch_page("login.py")

    st.html(CSS_PATH)
    _top_bar(authenticated, demo_mode)

    from app import main as run_interview

    st.set_page_config(layout="wide")
    run_interview()


dashboard_page()
