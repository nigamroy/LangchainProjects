import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from prompt import prompt
from schema import FeedbackAnalysis

# Load environment variables from the project-local .env file
load_dotenv(Path(__file__).with_name(".env"))

SAMPLE_FEEDBACKS = {
    "Select a sample...": "",
    "Late delivery + great product": (
        "The tea masala tastes excellent, but delivery was "
        "five days late. Please check what caused the delay."
    ),
    "Damaged packaging": (
        "The jar arrived cracked and spice powder spilled all over the box. "
        "Very disappointed with how fragile the packaging was."
    ),
    "Positive praise": (
        "Love the aroma and freshness! Arrived a day early and nicely sealed. "
        "Will definitely order again."
    ),
    "Safety concern": (
        "I noticed a torn safety seal and what looks like moisture clumping "
        "inside the packet. This needs immediate attention."
    ),
}

URGENCY_EMOJI = {
    "high": "🔴",
    "medium": "🟡",
    "low": "🟢",
}

SENTIMENT_EMOJI = {
    "positive": "😊",
    "negative": "😞",
    "neutral": "😐",
    "mixed": "😕",
}


@st.cache_resource
def get_chain():
    model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
    structured_model = model.with_structured_output(
        FeedbackAnalysis,
        method="json_schema",
    )
    return prompt | structured_model


def main():
    st.set_page_config(
        page_title="Customer Feedback Analyzer",
        page_icon="💬",
        layout="centered",
    )

    st.title("💬 Customer Feedback Analyzer")
    st.caption(
        "Analyze customer reviews into structured category, sentiment, urgency, "
        "summary, and suggested action using LangChain + Gemini."
    )

    has_api_key = bool(os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"))

    if not has_api_key:
        st.warning(
            "No `GEMINI_API_KEY` or `GOOGLE_API_KEY` found in `.env`. "
            "Add one to `Customer Feedback Analyzer/.env` before analyzing feedback."
        )

    selected_sample = st.selectbox(
        "Try a sample feedback (optional)",
        options=list(SAMPLE_FEEDBACKS.keys()),
    )

    feedback = st.text_area(
        "Customer feedback",
        value=SAMPLE_FEEDBACKS[selected_sample],
        height=140,
        placeholder="Paste or type customer feedback here...",
    )

    analyze_clicked = st.button(
        "Analyze Feedback",
        type="primary",
        disabled=not has_api_key,
    )

    if analyze_clicked:
        cleaned_feedback = feedback.strip()
        if not cleaned_feedback:
            st.error("Please enter some customer feedback first.")
            return

        with st.spinner("Analyzing feedback..."):
            try:
                chain = get_chain()
                result = chain.invoke({"feedback": cleaned_feedback})
            except Exception as error:
                st.error(f"Analysis failed: {error}")
                return

        if not isinstance(result, FeedbackAnalysis):
            st.error(f"Unexpected result type: {type(result).__name__}")
            return

        st.divider()
        st.subheader("Analysis Results")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(
                "Category",
                result.category.replace("_", " ").title(),
            )
        with col2:
            sentiment_icon = SENTIMENT_EMOJI.get(result.sentiment, "")
            st.metric(
                "Sentiment",
                f"{sentiment_icon} {result.sentiment.title()}".strip(),
            )
        with col3:
            urgency_icon = URGENCY_EMOJI.get(result.urgency, "")
            st.metric(
                "Urgency",
                f"{urgency_icon} {result.urgency.title()}".strip(),
            )

        st.markdown("### Summary")
        st.write(result.summary)

        st.markdown("### Suggested Action")
        st.info(result.suggested_action)

        with st.expander("View raw JSON output"):
            st.code(result.model_dump_json(indent=2), language="json")


if __name__ == "__main__":
    main()
