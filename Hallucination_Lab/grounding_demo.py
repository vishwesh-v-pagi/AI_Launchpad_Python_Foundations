import os
import requests
from pathlib import Path
from dotenv import load_dotenv

# 1. Load API configuration
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

MODEL = "openai.gpt-5.6-sol"

URL = "https://openai.generative.engine.capgemini.com/v1/chat/completions"

if not API_KEY:
    raise ValueError("OPENAI_API_KEY missing in .env")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}


# 2. Read the shop notice
notice_path = Path(__file__).parent / "shop_notice.txt"

if not notice_path.exists():
    raise FileNotFoundError("shop_notice.txt not found")

notice = notice_path.read_text(encoding="utf-8")


# 3. Questions
questions = [
    "What are the shop timings?",
    "Is home delivery free?",
    "What is the Diwali discount?"
]


# 4. Function to ask OpenAI
def ask_openai(prompt):

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_completion_tokens": 500
    }

    response = requests.post(
        URL,
        headers=HEADERS,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    # Track token consumption
    usage = result.get("usage", {})

    print("\nInput Tokens:", usage.get("prompt_tokens", "N/A"))
    print("Output Tokens:", usage.get("completion_tokens", "N/A"))
    print("Total Tokens:", usage.get("total_tokens", "N/A"))

    return (
        result["choices"][0]["message"]["content"]
        or "[No response]"
    )


try:

    # TEST A: WITHOUT GROUNDING
    print("\n" + "=" * 60)
    print("TEST A: WITHOUT GROUNDING")
    print("=" * 60)

    prompt_a = (
        "What are the shop timings of "
        "Shree Laxmi Kirana Store?"
    )

    print("\nQuestion:", prompt_a)
    print("\nOpenAI's answer:")

    print(ask_openai(prompt_a))


    # TEST B: WITH GROUNDING
    print("\n" + "=" * 60)
    print("TEST B: WITH GROUNDING")
    print("=" * 60)

    prompt_b = f"""
You are answering questions about a shop.

Use ONLY the information in the notice below.

Rules:
1. Do not use outside knowledge.
2. If information is missing, say "Not in the notice."
3. Do not guess or invent information.
4. Quote the exact supporting line from the notice.

SHOP NOTICE:
{notice}

QUESTIONS:
{chr(10).join(questions)}

Answer each question separately.
"""

    print("\nOpenAI's grounded answers:")

    print(ask_openai(prompt_b))


except requests.exceptions.HTTPError as e:
    print("\nAPI ERROR:", e)
    print("DETAILS:", e.response.text)

except requests.exceptions.RequestException as e:
    print("\nCONNECTION ERROR:", e)

except Exception as e:
    print("\nERROR:", e)


print("\n" + "=" * 60)
print("GROUNDING EXPERIMENT COMPLETED")
print("=" * 60)