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
# 2. TRUSTED SOURCE DOCUMENT
# --------------------------------------------------

POLICY = """
COMPANY TRAVEL POLICY

1. Manager approval is required before booking domestic travel.
2. Economy class is the default for domestic flights.
3. Hotel reimbursement is capped at Rs. 4,000 per night.
4. Expense claims must be submitted within 10 calendar days after the trip.
"""


# --------------------------------------------------
# 3. QUESTIONS TO TEST
# --------------------------------------------------

QUESTIONS = [
    "What is the hotel reimbursement limit?",
    "How many days do employees have to submit expenses?",
    "Can employees book international business-class flights?"
]


# --------------------------------------------------
# 4. FUNCTION TO CALL CAPGEMINI OPENAI API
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
                raise ValueError("No choices returned by API.")

            choice = choices[0]

            answer = (
                (choice.get("message") or {}).get("content") or ""
            )

            usage = result.get("usage", {})

            print(f"\nAPI Attempt: {attempt}")
            print("Input Tokens:", usage.get("prompt_tokens", "N/A"))
            print("Output Tokens:", usage.get("completion_tokens", "N/A"))
            print("Total Tokens:", usage.get("total_tokens", "N/A"))

            if answer.strip():
                return answer.strip()

            finish_reason = choice.get("finish_reason")

            print("Empty response.")
            print("Finish Reason:", finish_reason)

            if finish_reason != "length":
                break

            print("Retrying with higher token limit...")

        except requests.exceptions.HTTPError as error:
            print("API ERROR:", error.response.text)
            break

        except requests.exceptions.RequestException as error:
            print("CONNECTION ERROR:", error)
            break

    raise ValueError("No valid text response returned by AI.")


# --------------------------------------------------
# 5. ANSWER QUESTION USING POLICY
# --------------------------------------------------

def answer_question(question):

    prompt = f"""
You are a company policy assistant.

Answer the question using ONLY the policy document below.

IMPORTANT RULES:
1. Do not use outside knowledge.
2. Do not assume missing information.
3. If the policy does not contain the answer,
   clearly say it is not specified.
4. Evidence must be an exact quotation from the policy.
5. Never invent evidence.
6. Return valid JSON only.

POLICY DOCUMENT:
<<<POLICY_START>>>
{POLICY}
<<<POLICY_END>>>

QUESTION:
{question}

Return this JSON structure:

{{
    "answer": "Your answer",
    "supported": true,
    "evidence": ["Exact quotation from policy"]
}}

If unsupported, return:

{{
    "answer": "This is not specified in the provided policy.",
    "supported": false,
    "evidence": []
}}
"""

    raw_response = ask_ai(prompt)

    # Remove optional Markdown code fences
    cleaned_response = raw_response.strip()

    if cleaned_response.startswith("```"):
        lines = cleaned_response.splitlines()

        if lines[-1].strip() == "```":
            lines = lines[1:-1]
        else:
            lines = lines[1:]

        if lines and lines[0].strip().lower() == "json":
            lines = lines[1:]

        cleaned_response = "\n".join(lines)

    # Convert response into Python dictionary
    result = json.loads(cleaned_response)

    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object.")

    # --------------------------------------------------
    # 6. VALIDATE JSON STRUCTURE
    # --------------------------------------------------

    required_keys = [
        "answer",
        "supported",
        "evidence"
    ]

    for key in required_keys:
        if key not in result:
            raise ValueError(f"Missing required field: {key}")

    if not isinstance(result["answer"], str):
        raise ValueError("answer must be a string")

    if not isinstance(result["supported"], bool):
        raise ValueError("supported must be true or false")

    if not isinstance(result["evidence"], list):
        raise ValueError("evidence must be a list")

    # --------------------------------------------------
    # 7. VERIFY SUPPORTING EVIDENCE
    # --------------------------------------------------

    for quote in result["evidence"]:

        if not isinstance(quote, str):
            raise ValueError("Evidence must contain strings.")

        if not quote.strip() or quote not in POLICY:
            raise ValueError(
                f"Evidence not found in policy: {quote}"
            )

    # Supported answers must contain evidence
    if result["supported"] and not result["evidence"]:
        raise ValueError(
            "Supported answer must contain evidence."
        )

    # Unsupported answers must not contain evidence
    if not result["supported"] and result["evidence"]:
        raise ValueError(
            "Unsupported answer should not contain evidence."
        )

    if not result["supported"]:
        expected_answer = (
            "This is not specified in the provided policy."
        )

        if result["answer"] != expected_answer:
            raise ValueError(
                "Unsupported answer must use the specified fallback."
            )

    return result


# --------------------------------------------------
# 8. MAIN FUNCTION
# --------------------------------------------------

def main():

    results = []

    print("=" * 60)
    print("POLICY GROUNDING AND EVIDENCE VERIFICATION")
    print("Provider: CAPGEMINI OPENAI")
    print("Model:", MODEL)
    print("=" * 60)

    for question in QUESTIONS:

        print("\n" + "=" * 60)
        print("QUESTION:", question)

        try:
            result = answer_question(question)

            print("\nANSWER:", result["answer"])
            print("SUPPORTED:", result["supported"])
            print("EVIDENCE:", result["evidence"])

            results.append({
                "question": question,
                **result
            })

        except (
            requests.exceptions.RequestException,
            json.JSONDecodeError,
            ValueError,
            KeyError
        ) as error:
            print("ERROR:", error)

            results.append({
                "question": question,
                "error": str(error)
            })

    # --------------------------------------------------
    # 9. SAVE RESULTS TO JSON FILE
    # --------------------------------------------------

    output_folder = Path(__file__).resolve().parent / "outputs"

    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / "policy_qa_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("RESULTS SAVED SUCCESSFULLY!")
    print("File:", output_file)
    print("=" * 60)


if __name__ == "__main__":
    main()