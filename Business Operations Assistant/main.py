from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser
from langgraph.errors import GraphRecursionError

from tools import get_inventory, get_order, calculate_quote


def main():
    load_dotenv(Path(__file__).with_name(".env"))

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite"
    )

    agent = create_agent(
        model=model,
        tools=[get_inventory, get_order, calculate_quote],
        system_prompt=(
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
        ),
    )

    print("Business Operations Assistant")
    print("Each question is independent. Type 'exit' to quit.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            result = agent.invoke(
                {
                    "messages": [
                        {"role": "user", "content": question}
                    ]
                },
                config={"recursion_limit": 12},
            )
        except GraphRecursionError:
            print("The agent reached its execution limit. Try a simpler request.")
            continue
        except Exception as error:
            print(f"Request failed: {error}")
            continue

        # Inspect which tools the model requested.
        for message in result["messages"]:
            for call in getattr(message, "tool_calls", []):
                print(f"Tool used: {call['name']} | Arguments: {call['args']}")

        answer = StrOutputParser().invoke(result["messages"][-1])
        print("\nAssistant:", answer)


if __name__ == "__main__":
    main()
