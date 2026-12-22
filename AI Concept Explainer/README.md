# AI Concept Explainer

A terminal application that explains topics at beginner, intermediate,
or advanced level using Gemini and LangChain.

## Features

- Reusable prompt with topic and audience variables
- Explanation, practical example, and understanding-check question
- Input validation
- API error handling
- Repeated questions until the user types `exit`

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

Create `.env` and add your own key:

```dotenv
GOOGLE_API_KEY=your_api_key_here
```

Do not commit `.env` to Git.

## Run

```bash
python main.py
```

Enter a topic and level. Type `exit` at either prompt to quit.

## How it works

1. `get_topic()` validates the topic.
2. `get_level()` validates the audience level.
3. The prompt template formats the messages.
4. Gemini generates a response.
5. `StrOutputParser` extracts text for display.

The pipeline is composed using LangChain Expression Language:

`prompt | model | StrOutputParser()`

## Limitations

Requires internet access and Gemini API access.
Responses may contain factual errors.
Conversation history is not retained.