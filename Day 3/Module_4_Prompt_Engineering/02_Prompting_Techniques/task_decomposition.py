import os
import requests
from dotenv import load_dotenv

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


def ask_ai(prompt):

    token_limits = [1000, 3000, 6000]

    for attempt, max_tokens in enumerate(token_limits, start=1):

        print(f"\nAttempt {attempt} | Token limit: {max_tokens}")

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

        try:
            response = requests.post(
                URL,
                headers=HEADERS,
                json=payload,
                timeout=180
            )

            response.raise_for_status()

            result = response.json()

            choices = result.get("choices", [])

            if not choices:
                print("No choices returned.")
                print("API response:", result)
                continue

            choice = choices[0]

            message = choice.get("message") or {}

            answer = message.get("content")

            finish_reason = choice.get("finish_reason")

            usage = result.get("usage", {})

            print("Finish Reason:", finish_reason)
            print("Input Tokens:", usage.get("prompt_tokens", "N/A"))
            print("Output Tokens:", usage.get("completion_tokens", "N/A"))
            print("Total Tokens:", usage.get("total_tokens", "N/A"))

            if answer and answer.strip():
                return answer

            print("No visible answer returned.")

            if finish_reason != "length":
                print("Stopping retries: response was not truncated.")
                print("API message:", message)
                break

            print("Token limit reached. Retrying...")

        except requests.exceptions.HTTPError as e:
            print("API ERROR:", e.response.text)
            break

        except requests.exceptions.RequestException as e:
            print("CONNECTION ERROR:", e)
            break

        except (ValueError, TypeError) as e:
            print("RESPONSE ERROR:", e)
            break

    return "[No text response available from API]"


# BIG TASK
big_task_prompt = """
Plan a Diwali sale for a retail shop.

Provide a complete plan covering:
audience, offers, marketing, staff, stock, timeline and risks.
"""


# DECOMPOSED TASK
decomposed_prompt = """
We need to plan a Diwali sale for a retail shop.

Complete these four steps in order:

STEP 1: Identify the target customers and decide the offers.

STEP 2: Write a short promotional announcement.

STEP 3: Create a simple preparation timeline and staff schedule.

STEP 4: Identify five possible risks and suggest solutions.

Use simple language and practical examples.
Organise the answer under the four step headings.
"""


print("=" * 55)
print("TASK DECOMPOSITION DEMONSTRATION")
print("Model:", MODEL)
print("=" * 55)


print("\n[1] BIG TASK - SINGLE PROMPT")
print("-" * 55)

print(ask_ai(big_task_prompt))


print("\n[2] DECOMPOSED TASK - STEP BY STEP")
print("-" * 55)

print(ask_ai(decomposed_prompt))


print("\nDemonstration completed.")

