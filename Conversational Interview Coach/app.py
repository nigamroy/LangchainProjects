import os
from datetime import datetime
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI

from prompt import prompt

# Load environment variables from project-local .env
load_dotenv(Path(__file__).with_name(".env"))

DEFAULT_MAX_HISTORY = 12
START_MESSAGE = "Start my interview. Ask me the first question."
HINT_MESSAGE = (
    "Give me a small hint for the current question without revealing the full answer."
)
SKIP_MESSAGE = (
    "Let's skip the current question and move on to a different relevant interview question."
)

ROLE_PRESETS = [
    "Junior AI/ML Engineer",
    "Python Backend Developer",
    "Data Scientist",
    "Frontend Engineer (React)",
    "Full-Stack Engineer",
    "Machine Learning Engineer",
    "Custom...",
]

DIFFICULTY_LEVELS = ["beginner", "intermediate", "advanced"]

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 5rem;
        max-width: 860px;
    }
    .hero-card {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.14), rgba(14, 165, 233, 0.10));
        border: 1px solid rgba(99, 102, 241, 0.28);
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1.25rem;
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0 0 0.3rem 0;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        opacity: 0.85;
        margin: 0;
    }
    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 0.9rem;
    }
    .info-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.28rem 0.7rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(148, 163, 184, 0.32);
    }
    .welcome-card {
        background: rgba(148, 163, 184, 0.07);
        border: 1px dashed rgba(148, 163, 184, 0.38);
        border-radius: 14px;
        padding: 2rem 1.5rem;
        text-align: center;
        margin: 1rem 0 1.25rem 0;
    }
    .welcome-title {
        font-size: 1.2rem;
        font-weight: 600;
        margin-bottom: 0.4rem;
    }
    .welcome-desc {
        font-size: 0.94rem;
        opacity: 0.8;
        margin-bottom: 0.25rem;
    }
</style>
"""


@st.cache_resource
def get_chain():
    model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    return prompt | model | StrOutputParser()


def init_state():
    if "sessions" not in st.session_state:
        st.session_state.sessions = {
            "practice1": {
                "role": "Junior AI/ML Engineer",
                "difficulty": "beginner",
                "history": [],
                "created_at": datetime.now().strftime("%H:%M"),
            }
        }
    if "active_session" not in st.session_state:
        st.session_state.active_session = "practice1"
    if "pending_action" not in st.session_state:
        st.session_state.pending_action = None


def count_answers(history):
    """Count completed user answers (excluding the hidden initial start prompt)."""
    human_msgs = [m for m in history if isinstance(m, HumanMessage)]
    if human_msgs and human_msgs[0].content == START_MESSAGE:
        return max(0, len(human_msgs) - 1)
    return len(human_msgs)


def format_transcript(session_name: str, session_data: dict) -> str:
    lines = [
        f"# Interview Session: {session_name}",
        f"- **Role:** {session_data['role']}",
        f"- **Difficulty:** {session_data['difficulty']}",
        f"- **Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "---",
        "",
    ]
    for i, msg in enumerate(session_data["history"]):
        if i == 0 and isinstance(msg, HumanMessage) and msg.content == START_MESSAGE:
            continue
        speaker = "You" if isinstance(msg, HumanMessage) else "Coach"
        lines.append(f"**{speaker}:**\n\n{msg.content}\n")
    return "\n".join(lines)


def stream_coach_reply(chain, session_data: dict, user_input: str, max_history: int, show_user: bool = True):
    """Stream the coach's reply into chat UI and save only on full success."""
    if show_user:
        with st.chat_message("user", avatar="🙋"):
            st.markdown(user_input)

    history = session_data["history"]
    inputs = {
        "role": session_data["role"],
        "difficulty": session_data["difficulty"],
        "history": history[-max_history:],
        "user_input": user_input,
    }

    with st.chat_message("assistant", avatar="🧑‍💼"):
        try:
            reply = st.write_stream(chain.stream(inputs))
        except Exception as error:
            st.error(f"Response interrupted (not saved to history): {error}")
            return False

    reply_text = reply if isinstance(reply, str) else "".join(str(part) for part in reply)
    history.extend([
        HumanMessage(content=user_input),
        AIMessage(content=reply_text),
    ])
    return True


def render_sidebar(sessions: dict, active_name: str):
    session_data = sessions[active_name]

    with st.sidebar:
        st.header("🎯 Interview Setup")

        current_role = session_data["role"]
        preset_index = (
            ROLE_PRESETS.index(current_role)
            if current_role in ROLE_PRESETS
            else ROLE_PRESETS.index("Custom...")
        )
        selected_preset = st.selectbox(
            "Target Role",
            options=ROLE_PRESETS,
            index=preset_index,
        )
        if selected_preset == "Custom...":
            custom_default = "" if current_role in ROLE_PRESETS else current_role
            role_value = st.text_input(
                "Custom role",
                value=custom_default,
                placeholder="e.g., iOS Developer",
            ).strip()
            if role_value:
                session_data["role"] = role_value
        else:
            session_data["role"] = selected_preset

        diff_index = (
            DIFFICULTY_LEVELS.index(session_data["difficulty"])
            if session_data["difficulty"] in DIFFICULTY_LEVELS
            else 0
        )
        session_data["difficulty"] = st.selectbox(
            "Difficulty",
            options=DIFFICULTY_LEVELS,
            index=diff_index,
            format_func=lambda d: d.title(),
        )

        max_history = st.slider(
            "Memory window (messages)",
            min_value=4,
            max_value=24,
            value=DEFAULT_MAX_HISTORY,
            step=2,
            help="Latest N messages sent to Gemini on each turn.",
        )

        st.divider()
        st.header("🗂️ Sessions")

        session_names = list(sessions.keys())
        chosen_session = st.selectbox(
            "Active session",
            options=session_names,
            index=session_names.index(active_name),
            format_func=lambda name: f"{name}  ({count_answers(sessions[name]['history'])} turns)",
        )
        if chosen_session != active_name:
            st.session_state.active_session = chosen_session
            st.rerun()

        with st.form("new_session_form", clear_on_submit=True):
            new_name = st.text_input(
                "New session name",
                placeholder="e.g., system-design-prep",
            )
            create_clicked = st.form_submit_button("＋ Create Session", use_container_width=True)
            if create_clicked:
                cleaned = new_name.strip()
                if not cleaned:
                    st.warning("Enter a session name.")
                elif cleaned in sessions:
                    st.session_state.active_session = cleaned
                    st.rerun()
                else:
                    sessions[cleaned] = {
                        "role": session_data["role"],
                        "difficulty": session_data["difficulty"],
                        "history": [],
                        "created_at": datetime.now().strftime("%H:%M"),
                    }
                    st.session_state.active_session = cleaned
                    st.rerun()

        col_reset, col_del = st.columns(2)
        with col_reset:
            if st.button("🔄 Reset", use_container_width=True, help="Clear this session's history"):
                session_data["history"].clear()
                st.rerun()
        with col_del:
            can_delete = len(sessions) > 1
            if st.button(
                "🗑️ Delete",
                use_container_width=True,
                disabled=not can_delete,
                help="Delete the current session",
            ):
                del sessions[active_name]
                st.session_state.active_session = next(iter(sessions.keys()))
                st.rerun()

        if session_data["history"]:
            st.divider()
            transcript_md = format_transcript(active_name, session_data)
            st.download_button(
                "⬇️ Export Transcript (.md)",
                data=transcript_md,
                file_name=f"{active_name}_interview.md",
                mime="text/markdown",
                use_container_width=True,
            )

        with st.expander("ℹ️ How memory works"):
            st.caption(
                f"Uses LangChain's `MessagesPlaceholder` with your last "
                f"**{max_history} messages** per request. Responses stream live "
                f"and are only saved if the turn completes without error."
            )

    return max_history


def main():
    st.set_page_config(
        page_title="Conversational Interview Coach",
        page_icon="🎯",
        layout="centered",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    init_state()
    sessions = st.session_state.sessions
    active_name = st.session_state.active_session
    session_data = sessions[active_name]

    max_history = render_sidebar(sessions, active_name)

    turns = count_answers(session_data["history"])
    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-title">🎯 Conversational Interview Coach</div>
            <p class="hero-subtitle">
                Practice one question at a time with real-time streaming feedback,
                follow-up questions, and multi-session tracking.
            </p>
            <div class="pill-row">
                <span class="info-pill">💼 {session_data['role']}</span>
                <span class="info-pill">📊 {session_data['difficulty'].title()}</span>
                <span class="info-pill">🗂️ {active_name}</span>
                <span class="info-pill">💬 {turns} answered</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    has_api_key = bool(os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))
    if not has_api_key:
        st.warning(
            "No `GEMINI_API_KEY` or `GOOGLE_API_KEY` found in `.env`. "
            "Add one to `Conversational Interview Coach/.env` to start practicing."
        )
        return

    try:
        chain = get_chain()
    except Exception as error:
        st.error(f"Could not initialize the model: {error}")
        return

    history = session_data["history"]

    # Render existing conversation (hide internal initial start prompt)
    for idx, message in enumerate(history):
        if idx == 0 and isinstance(message, HumanMessage) and message.content == START_MESSAGE:
            continue
        if isinstance(message, HumanMessage):
            with st.chat_message("user", avatar="🙋"):
                st.markdown(message.content)
        elif isinstance(message, AIMessage):
            with st.chat_message("assistant", avatar="🧑‍💼"):
                st.markdown(message.content)

    # Empty session welcome state
    if not history and st.session_state.pending_action is None:
        st.markdown(
            f"""
            <div class="welcome-card">
                <div class="welcome-title">Ready for your {session_data['difficulty']} {session_data['role']} interview?</div>
                <p class="welcome-desc">
                    Click below to receive your first question. Answer naturally — your coach
                    will highlight what you got right, what to improve, and ask a follow-up.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _, center_col, _ = st.columns([1, 2, 1])
        with center_col:
            if st.button("🚀 Start Interview", type="primary", use_container_width=True):
                st.session_state.pending_action = ("start", START_MESSAGE)
                st.rerun()
        return

    # Quick helper controls during an active interview
    if history:
        st.write("")
        q_col1, q_col2, _ = st.columns([1, 1.3, 2])
        with q_col1:
            if st.button("💡 Give me a hint", use_container_width=True):
                st.session_state.pending_action = ("hint", HINT_MESSAGE)
                st.rerun()
        with q_col2:
            if st.button("⏭️ Skip / Next question", use_container_width=True):
                st.session_state.pending_action = ("skip", SKIP_MESSAGE)
                st.rerun()

    # Handle pending button actions (start / hint / skip)
    if st.session_state.pending_action is not None:
        action_type, action_text = st.session_state.pending_action
        st.session_state.pending_action = None
        show_user = action_type != "start"
        stream_coach_reply(chain, session_data, action_text, max_history, show_user=show_user)
        st.rerun()

    # Main chat input
    user_answer = st.chat_input("Type your answer here...")
    if user_answer:
        cleaned = user_answer.strip()
        if cleaned:
            stream_coach_reply(chain, session_data, cleaned, max_history, show_user=True)
            st.rerun()


if __name__ == "__main__":
    main()
