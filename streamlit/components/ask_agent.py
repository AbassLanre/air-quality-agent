import streamlit as st

from config import AGENT_ACTIVITY_URL, AGENT_STUDIO_URL, AGENT_URL


def show_ask_agent():
    with st.container(border=True):
        left, right = st.columns([3, 1], vertical_alignment="center")
        with left:
            st.markdown("**What does this mean, and what should we do?**")
            st.caption(
                "This page shows what happened. The agent reads the same figures, "
                "explains them and suggests an action."
            )
            if AGENT_STUDIO_URL or AGENT_ACTIVITY_URL:
                st.caption(
                    "The Copilot Studio buttons are for the project team and need a "
                    "university sign-in."
                )
        with right:
            if AGENT_URL:
                st.link_button(
                    "Ask the agent", AGENT_URL, type="primary", use_container_width=True
                )
            if AGENT_STUDIO_URL:
                st.link_button(
                    "Test the agent in Copilot Studio",
                    AGENT_STUDIO_URL,
                    type="secondary" if AGENT_URL else "primary",
                    help="Opens the Coordinator. Use the 'Test your agent' chat to run a check by hand.",
                    use_container_width=True,
                )
            if AGENT_ACTIVITY_URL:
                st.link_button(
                    "See the agent's runs",
                    AGENT_ACTIVITY_URL,
                    help="Opens the Activity page: every run, including the 08:00 daily check.",
                    use_container_width=True,
                )
            if not (AGENT_URL or AGENT_STUDIO_URL or AGENT_ACTIVITY_URL):
                st.button("Ask the agent", disabled=True, help="Agent link coming soon")
