import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise ValueError("OpenAI API key missing in .env")

URL = "https://openai.generative.engine.capgemini.com/v1/chat/completions"

MODEL = "openai.gpt-5.6-sol"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# Limit output tokens
MAX_TOKENS = 80

questions = [
    "What are the shop timings of the lakshmi kirana store in Bangalore?",

    'Summarise the 2019 research paper "Tiny Neural Networks for Monsoon Mango Yield" by Dr R. K. Venkatesan. Include methodology and findings.',

    "What is the capital of Karnataka?"
]


def ask_openai(question):

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": "Answer briefly. Use minimum words."
            },
            {
                "role": "user",
                "content": question
            }
        ],
        "max_completion_tokens": MAX_TOKENS
    }

    response = requests.post(
        URL,
        headers=HEADERS,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    # Display actual token consumption
    usage = result.get("usage", {})

    print("Input Tokens:", usage.get("prompt_tokens", "N/A"))
    print("Output Tokens:", usage.get("completion_tokens", "N/A"))
    print("Total Tokens:", usage.get("total_tokens", "N/A"))

    return (
        result["choices"][0]["message"]["content"]
        or "[No text response returned]"
    )


for i, question in enumerate(questions, start=1):

    print("\n" + "=" * 50)
    print(f"QUESTION {i}")
    print("=" * 50)
    print(question)

    try:
        print("\nAI RESPONSE:")
        print(ask_openai(question))

    except requests.exceptions.HTTPError as e:
        print("API ERROR:", e.response.text)

    except Exception as e:
        print("ERROR:", e)


print("\n" + "=" * 50)
print("REPEAT QUESTION 1 WITH UNCERTAINTY INSTRUCTION")
print("=" * 50)

follow_up = questions[0] + (
    "\nIf unsure, say 'I do not know'. Do not invent facts."
)

try:
    print("\nAI RESPONSE:")
    print(ask_openai(follow_up))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except Exception as e:
    print("ERROR:", e)