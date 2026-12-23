# LangChain Projects

A collection of beginner-friendly AI applications built with **Python**, **LangChain**, **Google Gemini**, **Pydantic**, and **Streamlit**.

## Projects

| Project | Description | Interface | Key Concepts |
| --- | --- | --- | --- |
| **[AI Concept Explainer](./AI%20Concept%20Explainer)** | Explains technical AI topics tailored to your chosen skill level (`beginner`, `intermediate`, `advanced`). | CLI | `ChatPromptTemplate`, LCEL (`prompt \| model \| StrOutputParser()`) |
| **[Customer Feedback Analyzer](./Customer%20Feedback%20Analyzer)** | Analyzes customer feedback into validated structured fields (`category`, `sentiment`, `urgency`, `summary`, `suggested_action`). | CLI & Streamlit UI | Pydantic schemas, `with_structured_output`, JSON export |
| **[Conversational Interview Coach](./Conversational%20Interview%20Coach)** | Multi-turn mock interview coach that asks one question at a time, streams feedback, and tracks named sessions. | CLI & Streamlit UI | `MessagesPlaceholder`, conversation memory window, streaming responses, multi-session state |
| **[Business Operations Assistant](./Business%20Operations%20Assistant)** | Tool-calling assistant for inventory lookups, order status tracking, and strict price quotations on sample data. | CLI & Streamlit UI | `@tool`, `create_agent`, `TypedDict` data models, validation, tool call tracing |

## Repository Structure

```text
LangchainProjects/
├── AI Concept Explainer/
│   ├── main.py
│   ├── prompt.py
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── Customer Feedback Analyzer/
│   ├── app.py              # Streamlit web UI
│   ├── main.py             # CLI version
│   ├── prompt.py
│   ├── schema.py           # Pydantic output schema
│   ├── test_schema.py
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── Conversational Interview Coach/
│   ├── app.py              # Streamlit web UI
│   ├── main.py             # CLI version
│   ├── prompt.py
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── Business Operations Assistant/
│   ├── app.py              # Streamlit web UI
│   ├── main.py             # CLI version (create_agent)
│   ├── tools.py            # @tool definitions
│   ├── data.py             # TypedDict sample inventory & orders
│   ├── test_tools.py       # Unit/validation tests
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── .gitignore
└── README.md
```

## Getting Started

Each project is self-contained with its own virtual environment, `requirements.txt`, and `.env.example`.

1. **Clone the repository**
   ```bash
   git clone https://github.com/nigamroy/LangchainProjects.git
   cd LangchainProjects
   ```

2. **Open a project and set up its virtual environment**
   ```bash
   cd "Conversational Interview Coach"   # or another project folder
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure your API key**
   ```bash
   cp .env.example .env
   ```
   Open `.env` and add your Gemini API key:
   ```dotenv
   GEMINI_API_KEY=your_api_key_here
   ```
   *(Never commit `.env` to Git — it is already ignored by `.gitignore`.)*

4. **Run the project**
   - **CLI:**
     ```bash
     python main.py
     ```
   - **Streamlit UI** *(Customer Feedback Analyzer, Conversational Interview Coach & Business Operations Assistant)*:
     ```bash
     streamlit run app.py
     ```

## Tech Stack

- [LangChain](https://python.langchain.com/) & `langchain-google-genai`
- Google Gemini (`gemini-3.5-flash-lite`)
- [Pydantic](https://docs.pydantic.dev/) for structured output validation
- [Streamlit](https://streamlit.io/) for interactive web UIs
- `python-dotenv` for local environment configuration

## Notes

- API keys and virtual environments (`.env`, `.venv/`) are excluded from version control.
- Generated output files such as `feedback_results.json` are excluded from version control.
- All projects require internet access and a valid Gemini API key.
