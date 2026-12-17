import json
import logging


logging.basicConfig(
    filename="logs/ai_service.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


logger = logging.getLogger(__name__)


from openai import OpenAI

from app.config import OPENAI_API_KEY, OPENAI_MODEL


def generate_summary(feedback):

    logger.info("Starting customer feedback analysis")

    if not OPENAI_API_KEY or not OPENAI_MODEL:
        raise ValueError("OpenAI configuration is missing.")

    client = OpenAI(
        api_key=OPENAI_API_KEY,
        timeout=60.0,
        max_retries=3
    )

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

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)

    return result


if __name__ == "__main__":

    sample_feedback = """
    The laptop performance is excellent.
    The battery backup is good.
    However, delivery was delayed by four days.
    """

    result = generate_summary(sample_feedback)

    print("\nSTRUCTURED AI ANALYSIS")
    print("-" * 40)

    print("Sentiment:", result["sentiment"])
    print("Positive Points:", result["positive_points"])
    print("Negative Points:", result["negative_points"])
    print("Suggested Improvement:", result["suggested_improvement"])