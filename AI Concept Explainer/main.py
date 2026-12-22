from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import StrOutputParser

from prompt import prompt


VALID_LEVELS = {"beginner", "intermediate", "advanced"}


def get_topic():
    while True:
        topic = input("\nWhat topic do you want to learn? ").strip()

        if topic.lower() == "exit":
            return None

        if topic:
            return topic

        print("Please enter a topic.")


def get_level():
    while True:
        level = input(
            "Your level (beginner/intermediate/advanced): "
        ).strip().lower()

        if level == "exit":
            return None

        if level in VALID_LEVELS:
            return level

        print("Please choose beginner, intermediate, or advanced.")


def main():
    load_dotenv()

    try:
        model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")
        chain = prompt | model | StrOutputParser()
    except Exception as error:
        print(f"Could not initialize the model: {error}")
        return

    print("AI Concept Explainer")
    print("Type 'exit' at either prompt to quit.")

    while True:
        topic = get_topic()
        if topic is None:
            break

        level = get_level()
        if level is None:
            break

        try:
            answer = chain.invoke({
                "topic": topic,
                "level": level,
            })
        except Exception as error:
            print(f"Could not generate an explanation: {error}")
            continue

        print("\nExplanation:\n")
        print(answer)

    print("Goodbye!")


if __name__ == "__main__":
    main()