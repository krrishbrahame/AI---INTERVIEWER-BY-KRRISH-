"""Premium landing page entrypoint for the AI Interviewer Streamlit app."""

from pathlib import Path

import streamlit as st

from brand import LOGO_PATH, logo_markup


CSS_PATH = Path(__file__).with_name("landing.css")


def _logo() -> None:
    st.html(
        f"""
        <div class="brand-lockup">
          {logo_markup()}
          <span>AI Interviewer</span>
        </div>
        """
    )


def _header() -> None:
    with st.container(key="landing-header"):
        logo_col, nav_col, action_col = st.columns([1.15, 2.8, 1.15], gap="small")
        with logo_col:
            _logo()
        with nav_col:
            st.html(
                """
                <nav class="desktop-nav" aria-label="Primary navigation">
                  <a href="#home">Home</a>
                  <a href="#how-it-works">How It Works</a>
                  <a href="#features">Features</a>
                  <a href="#about">About</a>
                </nav>
                """
            )
        with action_col:
            with st.container(key="nav-dashboard"):
                st.page_link(
                    "login.py",
                    label="Go to dashboard",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    width="stretch",
                )
            with st.container(key="mobile-menu"):
                with st.popover(
                    "Menu",
                    icon=":material/menu:",
                    key="mobile-menu-popover",
                ):
                    st.markdown(
                        """
                        [Home](#home)  
                        [How It Works](#how-it-works)  
                        [Features](#features)  
                        [About](#about)
                        """
                    )
                    st.page_link(
                        "login.py",
                        label="Go to dashboard",
                        icon=":material/arrow_forward:",
                        icon_position="right",
                        width="stretch",
                    )


def _hero() -> None:
    st.html('<div id="home" class="anchor-target"></div>')
    with st.container(key="hero-section"):
        left, right = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")
        with left:
            st.html(
                """
                <div class="eyebrow">
                  <span class="eyebrow-dot"></span>
                  AI-POWERED INTERVIEW PREPARATION
                </div>
                <h1>Your Next Interview.<br><span>Your Best Performance.</span></h1>
                <p class="hero-copy">
                  Practice real-world interviews with an AI interviewer, discover your
                  skill gaps, and get personalized feedback to become job-ready — in
                  just 5 minutes.
                </p>
                """
            )
            with st.container(key="hero-primary"):
                start_col, demo_col = st.columns(2, gap="small")
                with start_col:
                    st.page_link(
                        "login.py",
                        label="Start Your Interview",
                        icon=":material/arrow_forward:",
                        icon_position="right",
                        width="stretch",
                    )
                with demo_col:
                    with st.container(key="hero-demo"):
                        st.page_link(
                            "dashboard.py",
                            label="Try Demo",
                            icon=":material/play_arrow:",
                            icon_position="left",
                            query_params={"demo": "true"},
                            width="stretch",
                        )
            st.html(
                """
                <a class="secondary-link" href="#how-it-works">
                  See How It Works
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path d="m9 18 6-6-6-6"/>
                  </svg>
                </a>
                <p class="supporting-line">
                  5-minute interview <span>•</span> Personalized feedback
                  <span>•</span> Resume-based insights
                </p>
                """
            )
        with right:
            st.html(
                """
                <div class="product-preview" aria-label="AI Interviewer product preview">
                  <div class="preview-topbar">
                    <div>
                      <span class="preview-brand-dot"></span>
                      <strong>AI Interviewer</strong>
                    </div>
                    <span class="live-pill"><i></i> Live Interview</span>
                  </div>
                  <div class="preview-layout">
                    <div class="avatar-panel">
                      <div class="avatar-head">
                        <span class="avatar-status">AI Interviewer</span>
                        <span class="avatar-time">04:32</span>
                      </div>
                      <div class="avatar-figure" aria-hidden="true">
                        <svg viewBox="0 0 260 230">
                          <rect width="260" height="230" rx="18" fill="#eaf2ff"/>
                          <circle cx="130" cy="92" r="48" fill="#c8daf8"/>
                          <path d="M72 218c8-50 37-75 58-75s50 25 58 75" fill="#2563eb"/>
                          <circle cx="130" cy="88" r="37" fill="#f2c7a5"/>
                          <path d="M93 86c4-36 25-48 45-46 22 2 36 16 37 44-14-12-26-18-43-18-14 0-25 7-39 20Z" fill="#0f172a"/>
                          <path d="M115 92h2m26 0h2" stroke="#0f172a" stroke-width="5" stroke-linecap="round"/>
                          <path d="M119 111c7 6 15 6 22 0" fill="none" stroke="#9d5c4f" stroke-width="3" stroke-linecap="round"/>
                        </svg>
                      </div>
                      <div class="speaking-row">
                        <span class="speaking-label">Speaking</span>
                        <div class="waveform" aria-hidden="true">
                          <i></i><i></i><i></i><i></i><i></i><i></i><i></i>
                        </div>
                      </div>
                    </div>
                    <div class="preview-side">
                      <div class="profile-mini">
                        <span class="profile-avatar">KS</span>
                        <div><strong>Candidate profile</strong><small>AI Intern · Resume ready</small></div>
                      </div>
                      <div class="question-box">
                        <span>Question 02 / 05</span>
                        <p>Tell me about a project where you solved a challenging problem.</p>
                      </div>
                      <div class="score-mini">
                        <div class="score-mini-head">
                          <span>Interview Score</span><strong>82/100</strong>
                        </div>
                        <div class="score-line"><span>Communication</span><b>85</b></div>
                        <div class="score-line"><span>Technical Skills</span><b>78</b></div>
                        <div class="score-line"><span>Problem Solving</span><b>88</b></div>
                      </div>
                    </div>
                  </div>
                  <p class="mockup-note">Illustrative product preview</p>
                </div>
                """
            )


def _value_proposition() -> None:
    st.html('<div id="features" class="anchor-target"></div>')
    st.html(
        """
        <section class="section value-section">
          <div class="section-heading">
            <span class="section-kicker">Built for meaningful practice</span>
            <h2>More Than Just Practice.</h2>
            <p>Get the insights you need to turn interview practice into career progress.</p>
          </div>
          <div class="feature-grid">
            <article class="feature-card">
              <div class="icon-box">
                <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9 5 3-5 3Z"/></svg>
              </div>
              <h3>Practice with AI</h3>
              <p>Experience realistic job-role-based interviews with an AI interviewer that asks relevant questions.</p>
            </article>
            <article class="feature-card">
              <div class="icon-box">
                <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3m10-10h-3M5 12H2"/></svg>
              </div>
              <h3>Know Your Weaknesses</h3>
              <p>Receive personalized feedback on your answers and identify the skills you need to improve.</p>
            </article>
            <article class="feature-card">
              <div class="icon-box">
                <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2m-8 6h8"/></svg>
              </div>
              <h3>Build What Matters</h3>
              <p>Discover missing skills in your resume and get one practical project recommendation tailored to your goals.</p>
            </article>
          </div>
        </section>
        """
    )


def _how_it_works() -> None:
    st.html('<div id="how-it-works" class="anchor-target"></div>')
    st.html(
        """
        <section class="section process-section">
          <div class="section-heading">
            <span class="section-kicker">A clear path to confidence</span>
            <h2>Your Interview Journey, Simplified.</h2>
            <p>From resume upload to actionable feedback in four simple steps.</p>
          </div>
          <div class="process-grid">
            <article class="process-step">
              <div class="step-number">01</div>
              <div class="step-line"></div>
              <h3>Choose Your Role</h3>
              <p>Tell us your name and the job role you're preparing for.</p>
            </article>
            <article class="process-step">
              <div class="step-number">02</div>
              <div class="step-line"></div>
              <h3>Upload Your Resume</h3>
              <p>Share your resume so the interview can focus on your experience and skills.</p>
            </article>
            <article class="process-step">
              <div class="step-number">03</div>
              <div class="step-line"></div>
              <h3>Take the Interview</h3>
              <p>Choose video or text mode and complete your 5-minute AI-powered interview.</p>
            </article>
            <article class="process-step">
              <div class="step-number">04</div>
              <div class="step-line"></div>
              <h3>Get Your Scorecard</h3>
              <p>Review performance, answer feedback, skill gaps, and your next project.</p>
            </article>
          </div>
        </section>
        """
    )


def _interview_modes() -> None:
    st.html(
        """
        <section class="section modes-section">
          <div class="section-heading">
            <span class="section-kicker">Two ways to prepare</span>
            <h2>Interview Your Way.</h2>
            <p>Choose the format that feels right for your preparation.</p>
          </div>
          <div class="mode-grid">
            <article class="mode-panel">
              <div class="mode-preview video-preview">
                <div class="video-window">
                  <div class="video-label">AI Interviewer</div>
                  <div class="video-avatar">
                    <svg viewBox="0 0 180 150" aria-hidden="true">
                      <rect width="180" height="150" rx="14" fill="#dce9fb"/>
                      <circle cx="90" cy="60" r="32" fill="#f0c5a6"/>
                      <path d="M56 61c3-27 18-38 35-37 19 1 29 13 31 35-11-8-20-12-32-12-12 0-22 5-34 14Z" fill="#172033"/>
                      <path d="M45 150c6-37 27-55 45-55s39 18 45 55" fill="#2563eb"/>
                    </svg>
                  </div>
                  <div class="camera-preview"><span>Candidate</span></div>
                  <div class="video-controls"><i></i><i></i><i></i></div>
                </div>
              </div>
              <div class="mode-content">
                <h3>Video Interview</h3>
                <p>Practice speaking confidently with a visual AI interviewer in a realistic interview-style experience.</p>
                <ul>
                  <li>AI interviewer avatar</li>
                  <li>Realistic interview experience</li>
                  <li>Confidence-building practice</li>
                </ul>
              </div>
            </article>
            <article class="mode-panel">
              <div class="mode-preview chat-preview">
                <div class="chat-window">
                  <div class="chat-top"><span></span><strong>AI Interviewer</strong><i></i></div>
                  <div class="chat-message ai">Can you explain a project you're proud of?</div>
                  <div class="chat-message user">I built a dashboard to monitor API performance...</div>
                  <div class="chat-message ai">What was the main challenge?</div>
                  <div class="typing"><i></i><i></i><i></i></div>
                </div>
              </div>
              <div class="mode-content">
                <h3>Text Interview</h3>
                <p>Think through your answers and practice explaining your skills with a focused, text-based interview.</p>
                <ul>
                  <li>Question-by-question practice</li>
                  <li>Focused answer preparation</li>
                  <li>Clear feedback</li>
                </ul>
              </div>
            </article>
          </div>
        </section>
        """
    )
    video_col, text_col = st.columns(2, gap="large")
    with video_col:
        with st.container(key="video-mode-cta"):
            st.page_link(
                "login.py",
                label="Try Video Interview",
                icon=":material/arrow_forward:",
                icon_position="right",
                width="stretch",
            )
    with text_col:
        with st.container(key="text-mode-cta"):
            st.page_link(
                "login.py",
                label="Try Text Interview",
                icon=":material/arrow_forward:",
                icon_position="right",
                width="stretch",
            )


def _scorecard_preview() -> None:
    st.html(
        """
        <section class="section score-section">
          <div class="section-heading">
            <span class="section-kicker">Feedback you can act on</span>
            <h2>Understand Your Performance. Improve Your Next Attempt.</h2>
            <p>Your interview doesn't end with a score. It ends with a clear plan to get better.</p>
          </div>
          <div class="scorecard">
            <div class="scorecard-left">
              <div class="overall-score">
                <div class="score-ring"><span>82</span><small>/100</small></div>
                <div><span>Overall Score</span><strong>Strong foundation</strong></div>
              </div>
              <div class="category-scores">
                <div class="category-row">
                  <div><span>Communication</span><b>85 / 100</b></div>
                  <div class="progress"><i style="width:85%"></i></div>
                </div>
                <div class="category-row">
                  <div><span>Technical Knowledge</span><b>78 / 100</b></div>
                  <div class="progress"><i style="width:78%"></i></div>
                </div>
                <div class="category-row">
                  <div><span>Problem Solving</span><b>88 / 100</b></div>
                  <div class="progress"><i style="width:88%"></i></div>
                </div>
              </div>
            </div>
            <div class="scorecard-right">
              <div class="feedback-card">
                <span class="card-label">Answer Feedback</span>
                <h3>Explain how you would approach debugging a production issue.</h3>
                <p>Your answer demonstrates a structured approach. Consider explaining how you would prioritize the issue, identify the root cause, and validate the fix.</p>
              </div>
              <div class="insight-grid">
                <div class="insight-card">
                  <span class="card-label">Missing Skills</span>
                  <ul><li>API testing</li><li>System design fundamentals</li></ul>
                </div>
                <div class="insight-card project-card">
                  <span class="card-label">Recommended Project</span>
                  <strong>Build a REST API monitoring dashboard.</strong>
                </div>
              </div>
            </div>
          </div>
          <p class="mockup-note">Illustrative scorecard preview — not connected to live scoring</p>
        </section>
        """
    )


def _final_cta() -> None:
    st.html(
        """
        <section class="final-cta">
          <div class="cta-decoration cta-decoration-one"></div>
          <div class="cta-decoration cta-decoration-two"></div>
          <span class="section-kicker light">Start your next chapter</span>
          <h2>Your Dream Job Starts with Better Preparation.</h2>
          <p>Take your first 5-minute AI interview and discover what you need to improve.</p>
          <span class="cta-tagline">Practice. Learn. Improve.</span>
        </section>
        """
    )
    with st.container(key="final-dashboard"):
        st.page_link(
            "login.py",
            label="Go to Dashboard",
            icon=":material/arrow_forward:",
            icon_position="right",
            width="stretch",
        )


def _footer() -> None:
    st.html('<div id="about" class="anchor-target"></div>')
    with st.container(key="landing-footer"):
        brand_col, nav_col = st.columns([2, 1], gap="large")
        with brand_col:
            st.html(
                f"""
                <div class="footer-brand">
                  <div class="brand-lockup footer-logo">
                    {logo_markup()}
                    <span>AI Interviewer</span>
                  </div>
                  <p>An AI-powered platform helping students prepare for interviews and become job-ready.</p>
                </div>
                """
            )
        with nav_col:
            with st.container(key="footer-nav"):
                st.markdown(
                    "[Home](#home) · [How It Works](#how-it-works) · [Features](#features)"
                )
                st.page_link(
                    "login.py",
                    label="Dashboard",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    width="stretch",
                )
        st.html(
            """
            <div class="footer-bottom">
              © 2026 AI Interviewer. Built as a final-year academic project.
            </div>
            """
        )


def landing_page() -> None:
    st.html(CSS_PATH)
    _header()
    _hero()
    _value_proposition()
    _how_it_works()
    _interview_modes()
    _scorecard_preview()
    _final_cta()
    _footer()


st.set_page_config(
    page_title="AI Interviewer",
    page_icon=str(LOGO_PATH),
    layout="wide",
    initial_sidebar_state="collapsed",
)

landing = st.Page(
    landing_page,
    title="Home",
    icon=":material/home:",
    url_path="home",
    default=True,
)
login = st.Page(
    "login.py",
    title="Login",
    icon=":material/login:",
    url_path="login",
)
signup = st.Page(
    "signup.py",
    title="Create account",
    icon=":material/person_add:",
    url_path="signup",
)
dashboard = st.Page(
    "dashboard.py",
    title="Dashboard",
    icon=":material/dashboard:",
    url_path="dashboard",
)

page = st.navigation(
    [landing, login, signup, dashboard],
    position="hidden",
)
page.run()
