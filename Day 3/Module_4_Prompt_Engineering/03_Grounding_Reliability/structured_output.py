import os
import json
import requests
from pathlib import Path
from dotenv import load_dotenv

# --------------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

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


# --------------------------------------------------
# 2. AI FUNCTION
# --------------------------------------------------

def ask_ai(prompt):

    token_limits = [500, 1500, 3000]

    for attempt, max_tokens in enumerate(token_limits, start=1):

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
                timeout=120
            )

            response.raise_for_status()

            result = response.json()

            choices = result.get("choices", [])

            if not choices:
                print("No choices returned by API.")
                break

            choice = choices[0]
            answer = (choice.get("message") or {}).get("content") or ""

            usage = result.get("usage", {})

            print(f"\nAttempt: {attempt}")
            print("Input Tokens:", usage.get("prompt_tokens", "N/A"))
            print("Output Tokens:", usage.get("completion_tokens", "N/A"))
            print("Total Tokens:", usage.get("total_tokens", "N/A"))

            if answer.strip():
                return answer.strip()

            print("Empty response.")
            print("Finish Reason:", choice.get("finish_reason"))

            if choice.get("finish_reason") != "length":
                break

            print("Retrying with a higher token limit...")

        except requests.exceptions.HTTPError as error:
            print("API ERROR:", error.response.text)
            break

        except requests.exceptions.RequestException as error:
            print("CONNECTION ERROR:", error)
            break

        except (ValueError, TypeError, KeyError) as error:
            print("RESPONSE ERROR:", error)
            break

    return ""


# --------------------------------------------------
# 3. INPUT DATA
# --------------------------------------------------

employee_text = """
Anita from Pune joined the company today.
She works in the Data Analytics department.
Her experience is 3 years.
"""


# --------------------------------------------------
# 4. CREATE THE PROMPT
# --------------------------------------------------

prompt = f"""
Extract the following information from the employee text:

1. name
2. city
3. department
4. experience_years

Return ONLY valid JSON.

Use these exact keys:
name, city, department, experience_years

Rules:
1. Do not add markdown formatting.
2. Do not include explanations.
3. If information is missing, use null.
4. Return experience_years as an integer.
5. Do not invent information.

EMPLOYEE TEXT:
{employee_text}
"""


# --------------------------------------------------
# 5. SEND PROMPT TO AI
# --------------------------------------------------

print("=" * 60)
print("STRUCTURED OUTPUT - JSON DEMONSTRATION")
print("Provider: CAPGEMINI OPENAI")
print("Model:", MODEL)
print("=" * 60)

print("\nSending prompt to AI...")

reply = ask_ai(prompt)


# --------------------------------------------------
# 6. DISPLAY RAW AI RESPONSE
# --------------------------------------------------

print("\nRAW AI RESPONSE")
print("-" * 60)

print(reply if reply else "[No response returned]")


# --------------------------------------------------
# 7. VALIDATE AND CONVERT JSON
# --------------------------------------------------

print("\nVALIDATING JSON")
print("-" * 60)

try:

    if not reply.strip():
        raise ValueError("AI returned an empty response.")

    # Remove optional Markdown code fences
    cleaned_reply = reply.strip()

    if cleaned_reply.startswith("```"):

        lines = cleaned_reply.splitlines()

        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]

        if lines and lines[0].strip().lower() == "json":
            lines = lines[1:]

        cleaned_reply = "\n".join(lines)

    # Convert JSON text into Python dictionary
    data = json.loads(cleaned_reply)

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")

    # Check required fields
    required_keys = [
        "name",
        "city",
        "department",
        "experience_years"
    ]

    missing_keys = [
        key for key in required_keys if key not in data
    ]

    if missing_keys:
        raise KeyError(f"Missing fields: {missing_keys}")

    if (
        data["experience_years"] is not None
        and (
            type(data["experience_years"]) is not int
            or data["experience_years"] < 0
        )
    ):
        raise ValueError(
            "experience_years must be a non-negative integer or null."
        )

    print("JSON validation successful!")

    # --------------------------------------------------
    # 8. DISPLAY EXTRACTED INFORMATION
    # --------------------------------------------------

    print("\nEXTRACTED EMPLOYEE INFORMATION")
    print("-" * 60)

    for key in required_keys:
        print(f"{key}: {data[key]}")

    # --------------------------------------------------
    # 9. SAVE JSON FILE
    # --------------------------------------------------

    # Create outputs folder beside this Python script
    output_folder = Path(__file__).resolve().parent / "outputs"

    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / "extracted_employee.json"

    # Save formatted JSON
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nJSON FILE SAVED SUCCESSFULLY!")
    print("-" * 60)
    print(output_file)


except json.JSONDecodeError as error:
    print("Invalid JSON returned by AI.")
    print("Error:", error)

except KeyError as error:
    print("JSON is missing a required field.")
    print("Error:", error)

except ValueError as error:
    print("VALIDATION ERROR:", error)


print("\nDemonstration completed.")