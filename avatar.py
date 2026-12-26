"""Beyond Presence managed-agent embed for the Streamlit video mode."""

import re

import streamlit as st


def get_embed_url(agent_id: str | None) -> str | None:
    """Build the documented Beyond Presence iframe URL for a managed agent."""
    if not agent_id:
        return None
    clean_id = agent_id.strip().strip("/")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", clean_id):
        raise ValueError(
            "BEYOND_PRESENCE_AGENT_ID must be the agent ID copied from bey.chat."
        )
    return f"https://bey.chat/{clean_id}"


def render_avatar(agent_id: str | None) -> bool:
    """Render the Beyond Presence video agent when its ID is configured."""
    embed_url = get_embed_url(agent_id)
    if not embed_url:
        st.info(
            "Video mode needs a Beyond Presence managed-agent ID. Add "
            "`BEYOND_PRESENCE_AGENT_ID` to your `.env` file and restart Streamlit. "
            "You can continue in text mode now."
        )
        return False

    st.iframe(
        embed_url,
        height=620,
        alt="Beyond Presence interview avatar",
    )
    st.caption(
        "This is a Beyond Presence managed-agent embed. Its conversation is "
        "separate from this app; type or paste your answer transcript below so "
        "the Groq interviewer can score it against the question shown here."
    )
    return True
