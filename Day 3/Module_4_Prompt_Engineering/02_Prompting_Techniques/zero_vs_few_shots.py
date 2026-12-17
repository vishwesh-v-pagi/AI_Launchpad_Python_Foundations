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


# 3. ZERO-SHOT: No examples provided
zero_shot_prompt = """
Classify the following IT support ticket.

Choose only one category:
Access, Billing, or Bug.

Ticket: App crashes on upload.

Return only the category.
"""


# 4. FEW-SHOT: Examples provided
few_shot_prompt = """
Classify IT support tickets into:
Access, Billing, or Bug.

Follow these examples:

Ticket: Cannot log in to my account.
Category: Access

Ticket: Wrong invoice amount.
Category: Billing

Ticket: Application crashes when uploading a file.
Category: Bug

Now classify this new ticket:

Ticket: Password reset link is not working.

Return only the category.
"""


# 5. Run experiments
print("=" * 50)
print("ZERO-SHOT VS FEW-SHOT PROMPTING")
print("Provider: CAPGEMINI OPENAI")
print("Model:", MODEL)
print("=" * 50)


print("\n1. ZERO-SHOT RESULT")
print("-" * 50)

try:
    print("Category:", ask_ai(zero_shot_prompt))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except requests.exceptions.RequestException as e:
    print("CONNECTION ERROR:", e)


print("\n2. FEW-SHOT RESULT")
print("-" * 50)

try:
    print("Category:", ask_ai(few_shot_prompt))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except requests.exceptions.RequestException as e:
    print("CONNECTION ERROR:", e)


print("\nComparison completed.")