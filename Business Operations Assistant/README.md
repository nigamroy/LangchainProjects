# Business Operations Assistant

A terminal assistant built with Gemini and LangChain that uses
Python tools to answer questions about fictional business data.

## Features

- Inventory and price lookup
- Order status lookup
- Quotation calculation with stock checks
- Strict integer validation for quantities
- Automatic tool selection and execution
- Execution limits and request error handling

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

Example requests:

- How many oregano packets are available?
- What is the status of ORD001?
- Quote 80 packets of tea masala.
- Check ORD002 and quote the same product and quantity again.

Type `exit` to quit.

## How it works

1. The user submits a question.
2. Gemini selects tools and supplies arguments.
3. LangChain validates arguments and executes the Python tools.
4. Tool results are returned to the model.
5. The model requests additional tools or produces an answer.

## Tools

- `get_inventory`: retrieves stock and unit price.
- `get_order`: retrieves order details and status.
- `calculate_quote`: calculates a price and checks availability.

Money calculations use integer paise. Rupee amounts are formatted
as strings for display.

## Limitations

- Uses fictional local data, not a live business database.
- Cannot place orders, reserve stock, or change records.
- Each user question is independent; there is no chat memory.
- Prices are final sample prices with no additional tax calculation.
- Model interpretation and tool selection can still be incorrect.
- The execution limit counts graph steps, not individual tool calls.