# Conversational Interview Coach

A terminal interview coach built with Python, LangChain, and Gemini.

## Features

- Asks interview questions and provides feedback
- Uses conversation history for follow-up questions
- Supports separate named sessions
- Streams responses to the terminal
- Sends the latest 12 history messages per request
- Handles empty input and API failures

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create `.env` containing:

```dotenv
GOOGLE_API_KEY=your_api_key_here
```

Keep `.env` excluded from Git.

## Run

**Terminal version:**

```bash
python main.py
```

**Streamlit web UI:**

```bash
streamlit run app.py
```

## Commands

- `/switch NAME`: create or resume a session
- `/reset`: clear the current session and restart its interview
- `exit`: close the application

## How it works

The prompt combines system instructions, recent conversation history,
and the current user input.

The LangChain pipeline is:

`prompt | model | StrOutputParser()`

Responses are streamed to the terminal. Completed exchanges are saved
as HumanMessage and AIMessage objects in the selected session.

## Limitations

- Sessions exist only in memory and disappear when the app closes.
- Older messages outside the window are not sent to Gemini.
- The window limits message count, not token count.
- Full histories remain in local memory while the app runs.
- Model feedback can be inaccurate.
- Internet access and Gemini API access are required.