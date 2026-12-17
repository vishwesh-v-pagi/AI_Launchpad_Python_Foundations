import os
import requests
from dotenv import load_dotenv

# 1. Load API configuration
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

MODEL = os.getenv("OPENAI_MODEL")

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

    # Track token usage
    usage = result.get("usage", {})

    print("\nInput Tokens:", usage.get("prompt_tokens", "N/A"))
    print("Output Tokens:", usage.get("completion_tokens", "N/A"))
    print("Total Tokens:", usage.get("total_tokens", "N/A"))

    return (
        result["choices"][0]["message"]["content"]
        or "[No response returned]"
    )


# 3. PROMPT 1: VAGUE PROMPT
vague_prompt = """
Explain phishing attacks.
"""


# 4. PROMPT 2: STRUCTURED PROMPT
structured_prompt = """
ROLE:
Act as an experienced cybersecurity trainer.

CONTEXT:
You are teaching first-year engineering students
who have basic computer knowledge.

TASK:
Explain what phishing attacks are and how they work.

CONSTRAINTS:
Use simple English.
Avoid complicated technical terminology.
Keep the explanation under 200 words.

OUTPUT FORMAT:
1. Definition
2. How it works
3. One real-world-style example
4. Three prevention tips
"""


# 5. Run experiments
print("=" * 55)
print("PROMPT ANATOMY DEMONSTRATION")
print("Provider: CAPGEMINI OPENAI")
print("Model:", MODEL)
print("=" * 55)


print("\n[1] VAGUE PROMPT")
print("-" * 55)

try:
    print(ask_ai(vague_prompt))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except requests.exceptions.RequestException as e:
    print("CONNECTION ERROR:", e)


print("\n[2] STRUCTURED PROMPT")
print("-" * 55)

try:
    print(ask_ai(structured_prompt))

except requests.exceptions.HTTPError as e:
    print("API ERROR:", e.response.text)

except requests.exceptions.RequestException as e:
    print("CONNECTION ERROR:", e)


print("\nDemonstration completed.")