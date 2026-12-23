import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import ToolMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.errors import GraphRecursionError

from data import INVENTORY, ORDERS
from tools import calculate_quote, get_inventory, get_order

load_dotenv(Path(__file__).with_name(".env"))

SYSTEM_PROMPT = (
    "You are a business operations assistant using sample data. "
    "Use tools for inventory, pricing, quotations, and order status. "
    "Never invent business records or values. "
    "Use calculate_quote for quotation calculations. "
    "If required details are missing, ask for them. "
    "Quantities must be positive whole numbers; do not round them. "
    "Prices are final prices. Do not add extra taxes or charges. "
    "Report missing records and insufficient stock clearly. "
    "Your tools only read data and calculate quotes. "
    "Never claim to place orders, reserve stock, or modify records."
)

SAMPLE_PROMPTS = [
    "Do we have 80 packets of tea masala?",
    "What is the status of ORD001?",
    "Check ORD002 and quote the same product and quantity again.",
    "Quote 150 packets of tea masala.",
    "Quote 2.5 packets of tea masala.",
    "What is the status of order ORD999?",
    "Place an order for 50 packets of oregano.",
]

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 5rem;
        max-width: 900px;
    }
    .hero-card {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.14), rgba(59, 130, 246, 0.10));
        border: 1px solid rgba(16, 185, 129, 0.30);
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
        font-size: 0.96rem;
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
        padding: 0.28rem 0.72rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(148, 163, 184, 0.32);
    }
    .welcome-box {
        background: rgba(148, 163, 184, 0.07);
        border: 1px dashed rgba(148, 163, 184, 0.38);
        border-radius: 14px;
        padding: 1.5rem;
        margin: 0.5rem 0 1rem 0;
    }
</style>
"""


@st.cache_resource
def get_agent():
    model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    return create_agent(
        model=model,
        tools=[get_inventory, get_order, calculate_quote],
        system_prompt=SYSTEM_PROMPT,
    )


def extract_tool_trace(messages: list) -> list[dict]:
    """Pair each model tool_call with its corresponding ToolMessage result."""
    results_by_id: dict[str, str] = {}
    for msg in messages:
        if isinstance(msg, ToolMessage):
            results_by_id[msg.tool_call_id] = str(msg.content)

    trace = []
    for msg in messages:
        for call in getattr(msg, "tool_calls", []):
            call_id = call.get("id", "")
            raw_output = results_by_id.get(call_id)
            parsed_output = raw_output
            if raw_output:
                try:
                    parsed_output = json.loads(raw_output)
                except (json.JSONDecodeError, TypeError):
                    parsed_output = raw_output
            trace.append(
                {
                    "name": call.get("name", "unknown"),
                    "args": call.get("args", {}),
                    "output": parsed_output,
                }
            )
    return trace


def render_tool_trace(trace: list[dict]):
    if not trace:
        return
    label = f"🔧 Tools used ({len(trace)})"
    with st.expander(label, expanded=False):
        for idx, item in enumerate(trace, start=1):
            st.markdown(f"**{idx}. `{item['name']}`**")
            col_args, col_out = st.columns(2)
            with col_args:
                st.caption("Arguments")
                st.json(item["args"])
            with col_out:
                st.caption("Result")
                if isinstance(item["output"], (dict, list)):
                    st.json(item["output"])
                else:
                    st.code(str(item["output"]), language="text")


def render_sidebar():
    with st.sidebar:
        st.header("📦 Sample Inventory")
        inv_rows = [
            {
                "Product": details["name"],
                "ID": pid,
                "Stock": details["stock_packets"],
                "Price (₹)": f"{details['unit_price_paise'] / 100:.2f}",
                "Status": "✅" if details["stock_packets"] > 0 else "❌",
            }
            for pid, details in INVENTORY.items()
        ]
        st.dataframe(inv_rows, hide_index=True, use_container_width=True)

        st.header("🚚 Sample Orders")
        order_rows = [
            {
                "Order": oid,
                "Product": details["product_id"],
                "Qty": details["quantity"],
                "Status": details["status"].title(),
            }
            for oid, details in ORDERS.items()
        ]
        st.dataframe(order_rows, hide_index=True, use_container_width=True)

        st.divider()
        st.header("⚙️ Settings")
        recursion_limit = st.slider(
            "Execution limit (graph steps)",
            min_value=6,
            max_value=20,
            value=12,
            step=2,
            help="Maximum agent graph steps allowed per question.",
        )

        if st.button("🗑️ Clear Log", use_container_width=True):
            st.session_state.entries = []
            st.rerun()

        st.divider()
        st.caption(
            "**Note:** Each question is processed independently with no chat memory. "
            "Tools are strictly read-only and never place orders or modify records."
        )

    return recursion_limit


def run_query(agent, question: str, recursion_limit: int):
    st.session_state.entries.append({"role": "user", "content": question, "tools": []})
    with st.chat_message("user", avatar="👤"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="💼"):
        with st.spinner("Checking records and running tools..."):
            try:
                result = agent.invoke(
                    {"messages": [{"role": "user", "content": question}]},
                    config={"recursion_limit": recursion_limit},
                )
            except GraphRecursionError:
                msg = "The agent reached its execution limit. Try a simpler request."
                st.warning(msg)
                st.session_state.entries.append(
                    {"role": "assistant", "content": msg, "tools": []}
                )
                return
            except Exception as error:
                msg = f"Request failed: {error}"
                st.error(msg)
                st.session_state.entries.append(
                    {"role": "assistant", "content": msg, "tools": []}
                )
                return

        trace = extract_tool_trace(result["messages"])
        answer = StrOutputParser().invoke(result["messages"][-1])

        st.markdown(answer)
        render_tool_trace(trace)

        st.session_state.entries.append(
            {"role": "assistant", "content": answer, "tools": trace}
        )


def main():
    st.set_page_config(
        page_title="Business Operations Assistant",
        page_icon="💼",
        layout="centered",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    if "entries" not in st.session_state:
        st.session_state.entries = []
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    recursion_limit = render_sidebar()

    st.markdown(
        f"""
        <div class="hero-card">
            <div class="hero-title">💼 Business Operations Assistant</div>
            <p class="hero-subtitle">
                Tool-calling LangChain + Gemini assistant for inventory lookups,
                order tracking, and strict price quotations.
            </p>
            <div class="pill-row">
                <span class="info-pill">🔧 3 Active Tools</span>
                <span class="info-pill">📦 {len(INVENTORY)} Products</span>
                <span class="info-pill">🚚 {len(ORDERS)} Orders</span>
                <span class="info-pill">🔒 Read-Only Data</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    has_api_key = bool(os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))
    if not has_api_key:
        st.warning(
            "No `GEMINI_API_KEY` or `GOOGLE_API_KEY` found in `.env`. "
            "Add one to `Business Operations Assistant/.env` before sending questions."
        )
        return

    try:
        agent = get_agent()
    except Exception as error:
        st.error(f"Could not initialize the agent: {error}")
        return

    # Empty state with one-click example prompts
    if not st.session_state.entries and st.session_state.pending_question is None:
        st.markdown(
            """
            <div class="welcome-box">
                <strong>Try a sample question below, or type your own at the bottom.</strong>
                <br/><span style="opacity:0.8;font-size:0.9rem;">
                Each question runs independently and displays the exact tools Gemini called.
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        cols = st.columns(2)
        for idx, sample in enumerate(SAMPLE_PROMPTS):
            with cols[idx % 2]:
                if st.button(sample, key=f"sample_{idx}", use_container_width=True):
                    st.session_state.pending_question = sample
                    st.rerun()

    # Render previous independent Q&A entries
    for entry in st.session_state.entries:
        avatar = "👤" if entry["role"] == "user" else "💼"
        with st.chat_message(entry["role"], avatar=avatar):
            st.markdown(entry["content"])
            if entry["role"] == "assistant":
                render_tool_trace(entry.get("tools", []))

    # Execute queued sample prompt
    if st.session_state.pending_question is not None:
        q = st.session_state.pending_question
        st.session_state.pending_question = None
        run_query(agent, q, recursion_limit)
        st.rerun()

    # Chat input for new independent question
    user_question = st.chat_input(
        "Ask about stock, pricing, quotes, or order status..."
    )
    if user_question:
        cleaned = user_question.strip()
        if cleaned:
            run_query(agent, cleaned, recursion_limit)
            st.rerun()


if __name__ == "__main__":
    main()
