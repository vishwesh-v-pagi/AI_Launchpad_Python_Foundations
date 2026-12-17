import os
import requests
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


# 2. Function to run experiments
def run_experiment(title, prompt, temperature, max_tokens):

    print("\n" + "=" * 60)
    print(title)
    print(f"Temperature: {temperature} | Token limit: {max_tokens}")
    print("=" * 60)

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_completion_tokens": max_tokens
    }

    # Temperature is optional for reasoning models.
    # Add it only if your model supports custom temperature.
    if temperature is not None:
        payload["temperature"] = temperature

    try:
        response = requests.post(
            URL,
            headers=HEADERS,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        answer = result["choices"][0]["message"]["content"]

        print(answer or "[No text returned]")

        # Token usage tracking
        usage = result.get("usage", {})

        print("\nInput tokens:", usage.get("prompt_tokens", "N/A"))
        print("Output tokens:", usage.get("completion_tokens", "N/A"))
        print("Total tokens used:", usage.get("total_tokens", "N/A"))

    except requests.exceptions.HTTPError as e:
        print("API ERROR:", e.response.text)

    except requests.exceptions.RequestException as e:
        print("CONNECTION ERROR:", e)

    except (KeyError, IndexError, ValueError) as e:
        print("RESPONSE ERROR:", e)


# 3. Run experiments

# JOB 1: Creative writing
run_experiment(
    "JOB 1: WEDDING MESSAGE",
    "Write a creative, memorable wedding message in 3 sentences.",
    temperature=1.0,
    max_tokens=150
)


# JOB 2: Accuracy
run_experiment(
    "JOB 2: LOAN INSTRUCTIONS",
    """
    Use ONLY these facts:
    Step 1: Complete the application form.
    Step 2: Submit identity and address proof.
    Step 3: Wait for bank verification.

    Explain the application process.
    Do not add any other steps.
    """,
    temperature=0.1,
    max_tokens=150
)


# JOB 3: Cost optimization
run_experiment(
    "JOB 3: SIMPLE CUSTOMER QUESTION",
    "A customer asks: What time does the shop open? "
    "It opens at 9 AM. Answer in one short sentence.",
    temperature=0.2,
    max_tokens=30
)

print("\n" + "=" * 60)
print("ALL EXPERIMENTS COMPLETED")
print("=" * 60)