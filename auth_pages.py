"""Professional login and account creation pages."""

from pathlib import Path

import streamlit as st

from auth_store import AccountError, AccountExistsError, authenticate, create_account
from brand import logo_markup


CSS_PATH = Path(__file__).with_name("landing.css")
AUTH_CSS_PATH = Path(__file__).with_name("auth.css")


def _load_styles() -> None:
    st.html(CSS_PATH)
    st.html(AUTH_CSS_PATH)


def _auth_header() -> None:
    st.html(
        f"""
        <div class="auth-header">
          <div class="brand-lockup">
            {logo_markup()}
            <span>AI Interviewer</span>
          </div>
          <a href="#auth-content">Secure account access</a>
        </div>
        """
    )


def _set_authenticated(account: dict[str, object]) -> None:
    st.session_state["authenticated"] = True
    st.session_state["auth_email"] = account["email"]
    st.session_state["auth_name"] = account["full_name"]
    st.session_state["demo_mode"] = False


def _auth_intro() -> None:
    st.html(
        """
        <div class="auth-intro">
          <span class="section-kicker light">Your interview preparation workspace</span>
          <h2>Practice with purpose.<br>Walk in prepared.</h2>
          <p>
            Use your resume to get role-specific questions, focused feedback,
            and a clear plan for your next interview.
          </p>
          <div class="auth-benefits">
            <span><i>✓</i> Resume-based questions</span>
            <span><i>✓</i> Text or video practice</span>
            <span><i>✓</i> Explainable scorecard</span>
          </div>
        </div>
        """
    )


def login_page() -> None:
    _load_styles()
    _auth_header()
    with st.container(key="auth-content"):
        left, right = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")
        with left:
            _auth_intro()
        with right:
            with st.container(key="auth-card"):
                st.html(
                    """
                    <div class="auth-card-heading">
                      <span>Welcome back</span>
                      <h1>Sign in to your account</h1>
                      <p>Continue your interview preparation.</p>
                    </div>
                    """
                )
                with st.form("login_form"):
                    email = st.text_input(
                        "Email address",
                        placeholder="you@example.com",
                        max_chars=254,
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                        max_chars=128,
                    )
                    submitted = st.form_submit_button(
                        "Sign in",
                        type="primary",
                        width="stretch",
                    )

                if submitted:
                    try:
                        account = authenticate(email, password)
                    except AccountError as error:
                        st.error(str(error))
                    else:
                        if account is None:
                            st.error("Email or password is incorrect.")
                        else:
                            _set_authenticated(account)
                            st.switch_page("dashboard.py")

                with st.container(key="auth-switch"):
                    st.markdown("New to AI Interviewer?")
                    st.page_link(
                        "signup.py",
                        label="Create an account",
                        icon=":material/person_add:",
                        icon_position="left",
                        width="stretch",
                    )
                st.html('<div class="auth-divider"><span>or</span></div>')
                st.page_link(
                    "dashboard.py",
                    label="Try Demo",
                    icon=":material/play_arrow:",
                    icon_position="left",
                    query_params={"demo": "true"},
                    width="stretch",
                )


def signup_page() -> None:
    _load_styles()
    _auth_header()
    with st.container(key="auth-content"):
        left, right = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")
        with left:
            _auth_intro()
        with right:
            with st.container(key="auth-card"):
                st.html(
                    """
                    <div class="auth-card-heading">
                      <span>Create your workspace</span>
                      <h1>Start preparing today</h1>
                      <p>Your account is stored locally for this project.</p>
                    </div>
                    """
                )
                with st.form("signup_form"):
                    full_name = st.text_input(
                        "Full name",
                        placeholder="Your name",
                        max_chars=80,
                    )
                    email = st.text_input(
                        "Email address",
                        placeholder="you@example.com",
                        max_chars=254,
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="At least 8 characters",
                        max_chars=128,
                    )
                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        placeholder="Repeat your password",
                        max_chars=128,
                    )
                    submitted = st.form_submit_button(
                        "Create account",
                        type="primary",
                        width="stretch",
                    )

                if submitted:
                    if password != confirm_password:
                        st.error("Passwords do not match.")
                    else:
                        try:
                            account = create_account(full_name, email, password)
                        except (AccountError, AccountExistsError) as error:
                            st.error(str(error))
                        else:
                            _set_authenticated(account)
                            st.switch_page("dashboard.py")

                with st.container(key="auth-switch"):
                    st.markdown("Already have an account?")
                    st.page_link(
                        "login.py",
                        label="Sign in",
                        icon=":material/login:",
                        icon_position="left",
                        width="stretch",
                    )
                st.html('<div class="auth-divider"><span>or</span></div>')
                st.page_link(
                    "dashboard.py",
                    label="Try Demo",
                    icon=":material/play_arrow:",
                    icon_position="left",
                    query_params={"demo": "true"},
                    width="stretch",
                )
