from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser

from prompt import prompt

MAX_HISTORY_MESSAGES = 12

def stream_response(chain, inputs):
    chunks = []
    print("\nCoach: ", end="", flush=True)

    try:
        for chunk in chain.stream(inputs):
            print(chunk, end="", flush=True)
            chunks.append(chunk)
    except Exception:
        print("\n[Response interrupted; it was not saved to history.]")
        raise

    print()
    return "".join(chunks)

def main():
    load_dotenv(Path(__file__).with_name(".env"))

    sessions = {}
    session_id = "practice1"
    history = sessions.setdefault(session_id, [])

    role = "junior AI/ML engineer"
    difficulty = "beginner"
    start_message = "Start my interview. Ask me the first question."

    try:
        model = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite"
        )
        chain = prompt | model | StrOutputParser()
    except Exception as error:
        print(f"Could not initialize the model: {error}")
        return

    print("Commands: /switch SESSION_NAME, /reset, exit")
    print(f"\nCurrent session: {session_id}")

    while True:
        # Start an interview when the selected history is empty.
        if not history:
            try:
                question = stream_response(chain, {
                    "role": role,
                    "difficulty": difficulty,
                    "history": history[-MAX_HISTORY_MESSAGES:],
                    "user_input": start_message,
                })
            except Exception as error:
                print(f"Could not start the session: {error}")

                command = input(
                    "Press Enter to retry, or type 'exit': "
                ).strip().lower()

                if command == "exit":
                    break

                continue

            history.extend([
                HumanMessage(content=start_message),
                AIMessage(content=question),
            ])

            

        answer = input(f"\n[{session_id}] Your answer: ").strip()

        if answer.lower() == "exit":
            break

        if not answer:
            print("Please enter an answer.")
            continue

        parts = answer.split(maxsplit=1)
        command = parts[0].lower()

        if command == "/switch":
            if len(parts) < 2:
                print("Usage: /switch SESSION_NAME")
                continue

            session_id = parts[1].strip()
            history = sessions.setdefault(session_id, [])

            print(f"\nCurrent session: {session_id}")

            if history:
                print("\nCoach:", history[-1].content)

            continue

        if command == "/reset":
            history.clear()
            print(f"Cleared session: {session_id}")
            continue

        if answer.startswith("/"):
            print("Unknown command. Use /switch SESSION_NAME or /reset.")
            continue

        try:
            reply = stream_response(chain, {
                "role": role,
                "difficulty": difficulty,
                "history": history[-MAX_HISTORY_MESSAGES:],
                "user_input": answer,
            })
        except Exception as error:
            print(f"Could not get feedback: {error}")
            print("Please submit your answer again.")
            continue

        history.extend([
            HumanMessage(content=answer),
            AIMessage(content=reply),
        ])

    print("Interview ended.")


if __name__ == "__main__":
    main()