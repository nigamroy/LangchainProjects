# Customer Feedback Analyzer

Analyzes customer feedback using Gemini and LangChain, returning
structured results validated with Pydantic.

## Features

- Classifies the primary feedback category
- Identifies sentiment and urgency
- Generates a summary and suggested action
- Processes multiple feedback messages
- Handles individual request failures
- Exports successful analyses to JSON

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

Create a `.env` file containing:

```dotenv
GOOGLE_API_KEY=your_api_key_here
```

Keep `.env` excluded from Git.

## Usage

Edit the `feedbacks` list in `main.py`, then run:

```bash
python main.py
```

Results appear in the terminal. Successful analyses are saved to
`feedback_results.json`, replacing the previous file.

To launch the Streamlit web UI:

```bash
streamlit run app.py
```

## Workflow

1. Format each feedback using a prompt template.
2. Request structured output from Gemini.
3. Validate the response using the FeedbackAnalysis schema.
4. Display results and report individual failures.
5. Export successful results alongside their original feedback.

## Limitations

- Requires internet access and Gemini API access.
- Each feedback makes a separate model request.
- Schema validation does not guarantee correct classifications.
- Only the primary category is selected.
- Suggested actions are recommendations; nothing is executed.