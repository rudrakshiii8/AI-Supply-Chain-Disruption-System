import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def main():
    models = [
        "gemini-3.5-flash",
        "gemini-3.8-flash",
    ]

    for model in models:
        print(f"\nTesting model: {model}")

        try:
            response = client.models.generate_content(
                model=model,
                contents="Explain in 3 simple sentences how an AI agent detects delayed shipments."
            )

            print("SUCCESS!")
            print(response.text)

        except Exception as error:
            print("FAILED:", type(error).__name__, error)


if __name__ == "__main__":
    main()