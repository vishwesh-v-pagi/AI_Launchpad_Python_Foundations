import os
import requests
from dotenv import load_dotenv

# 1. Load API configuration
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "openai.gpt-6-luna")

URL = "https://openai.generative.engine.capgemini.com/v1/chat/completions"

if not API_KEY:
    raise ValueError("OPENAI_API_KEY missing in .env")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}


# 2. Function to ask OpenAI
def ask_ai(prompt):

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_completion_tokens": 150
    }

    response = requests.post(
        URL,
        headers=HEADERS,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    # Track token usage
    usage = result.get("usage", {})

    print("\nInput Tokens:", usage.get("prompt_tokens", "N/A"))
    print("Output Tokens:", usage.get("completion_tokens", "N/A"))
    print("Total Tokens:", usage.get("total_tokens", "N/A"))

    return (
        result["choices"][0]["message"]["content"]
        or "[No response returned]"
    )


# 3. Same task, different roles

bank_officer_prompt = """
You are a friendly bank officer.
Explain what a fixed deposit is in 2 sentences.
Use simple, friendly language.
"""

school_teacher_prompt = """
You are a school teacher explaining a concept to students.
Explain what a fixed deposit is in 2 sentences.
Use simple, classroom-friendly language.
"""


# 4. Run experiments

print("=" * 55)
print("ROLE PROMPTING DEMONSTRATION")
print("Provider: CAPGEMINI OPENAI")
print("Model:", MODEL)
print("=" * 55)


print("\n[1] BANK OFFICER")
print("-" * 55)

try:
    print(ask_ai(bank_officer_prompt))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except requests.exceptions.RequestException as e:
    print("CONNECTION ERROR:", e)


print("\n[2] SCHOOL TEACHER")
print("-" * 55)

try:
    print(ask_ai(school_teacher_prompt))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except requests.exceptions.RequestException as e:
    print("CONNECTION ERROR:", e)


print("\nDemonstration completed.")