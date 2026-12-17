
import pandas as pd
import logging
import time
from pathlib import Path

from app.ai_service import generate_summary

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data" / "cleaned_feedback.csv"
OUTPUT_FILE = PROJECT_ROOT / "outputs" / "batch_analysis.csv"

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=PROJECT_ROOT / "logs" / "batch_processor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def process_batch(batch_size=5):

    df = pd.read_csv(INPUT_FILE)

    # Start with a small sample
    batch = df.head(batch_size).copy()

    results = []

    for index, row in batch.iterrows():

        feedback = f"""
        Product: {row['product_name']}
        Rating: {row['Rate']}
        Review: {row['Review']}
        Summary: {row['Summary']}
        """

        try:
            logger.info("Processing record %s", index)

            analysis = generate_summary(feedback)

            results.append({
                "product_name": row["product_name"],
                "rating": row["Rate"],
                "review": row["Review"],
                "actual_sentiment": row["Sentiment"],
                "ai_sentiment": analysis["sentiment"],
                "positive_points": "; ".join(
                    analysis["positive_points"]
                ),
                "negative_points": "; ".join(
                    analysis["negative_points"]
                ),
                "suggested_improvement":
                    analysis["suggested_improvement"]
            })

            logger.info("Record %s completed", index)

        except Exception as error:
            logger.exception("Record %s failed: %s", index, error)

            results.append({
                "product_name": row["product_name"],
                "rating": row["Rate"],
                "review": row["Review"],
                "actual_sentiment": row["Sentiment"],
                "ai_sentiment": "ERROR",
                "positive_points": "",
                "negative_points": "",
                "suggested_improvement": str(error)
            })

        # Controlled pacing between model requests
        time.sleep(2)

    result_df = pd.DataFrame(results)

    result_df.to_csv(OUTPUT_FILE, index=False)

    print("\nBATCH PROCESSING COMPLETED")
    print("Records processed:", len(results))
    print("Output file:", OUTPUT_FILE)
    print("\nResults:")
    print(result_df[[
        "actual_sentiment",
        "ai_sentiment"
    ]].to_string(index=False))


if __name__ == "__main__":
    process_batch(batch_size=5)
