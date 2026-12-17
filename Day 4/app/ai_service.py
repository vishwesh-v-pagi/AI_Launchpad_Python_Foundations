import json
import requests
from app.config import OPENAI_API_KEY, OPENAI_MODEL


def generate_summary(feedback):

    if not OPENAI_API_KEY or not OPENAI_MODEL:
        raise ValueError("OpenAI configuration is missing.")

    url = "https://openai.generative.engine.capgemini.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
    Analyse the customer feedback below.

    Return ONLY a valid JSON object with these fields:

    {{
        "sentiment": "Positive, Negative, or Mixed",
        "positive_points": [],
        "negative_points": [],
        "suggested_improvement": ""
    }}

    Do not invent information.
    Use only the supplied feedback.

    Customer Feedback:
    {feedback}
    """

    payload = {
        "model": OPENAI_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are a customer feedback analyst. Return only valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.2
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        content = data["choices"][0]["message"]["content"]

        # Convert JSON string into Python dictionary
        if isinstance(content, str):
            result = json.loads(content)
        elif isinstance(content, dict):
            result = content
        else:
            raise ValueError("Unexpected response content format.")

        # Validate required fields
        required_fields = [
            "sentiment",
            "positive_points",
            "negative_points",
            "suggested_improvement"
        ]

        for field in required_fields:
            if field not in result:
                raise ValueError(f"Missing field: {field}")

        return result

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"API Error: {e}") from e

    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as e:
        raise ValueError(f"Invalid API response: {e}") from e


if __name__ == "__main__":

    sample_feedback = """
    The laptop performance is excellent.
    The battery backup is good.
    However, delivery was delayed by four days.
    """

    try:
        result = generate_summary(sample_feedback)

        print("\nSTRUCTURED AI ANALYSIS")
        print("-" * 40)

        print("Sentiment:", result["sentiment"])
        print("Positive Points:", result["positive_points"])
        print("Negative Points:", result["negative_points"])
        print("Suggested Improvement:", result["suggested_improvement"])

    except Exception as e:
        print("Error:", e)
