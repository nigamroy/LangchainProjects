from langchain_core import output_parsers
from dotenv import load_dotenv
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from schema import FeedbackAnalysis
from prompt import prompt
import json


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite"
    )

    structured_model = model.with_structured_output(
        FeedbackAnalysis
    ,method="json_schema"
    )

    chain = prompt | structured_model

    feedbacks = [
    "The spice tastes excellent. I'm very happy with it.",
    "The packet arrived torn. Please replace it.",
    "I found a piece of glass inside the sealed packet."
    ]

    inputs = [{"feedback": fb} for fb in feedbacks]

    try: 
        results = chain.batch(inputs,
    config={"max_concurrency": 2},
    return_exceptions=True)

    except Exception as error:
        print(f"Analysis failed: {error}")
        return

    records = []

    for feedback, result in zip(feedbacks, results):
        print(f"\nFeedback: {feedback}")

        if isinstance(result, Exception):
            print(f"Analysis failed: {result}")
            continue

        if not isinstance(result, FeedbackAnalysis):
            print(f"Unexpected result type: {type(result).__name__}")
            continue

        records.append({
            "feedback": feedback,
            "analysis": result.model_dump(mode="json")
        })

    

        print("\nAnalysis:")
        print(result.model_dump_json(indent=2))

        print("\nIndividual fields:")
        print("Category:", result.category)
        print("Sentiment:", result.sentiment)
        print("Urgency:", result.urgency)

    output_path = Path(__file__).with_name("feedback_results.json")

    try:
        with output_path.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=2, ensure_ascii=False)
    except OSError as error:
        print(f"Could not save results: {error}")
    else:
        print(f"\nSaved {len(records)} analyses to {output_path.name}")


if __name__ == "__main__":
    main()