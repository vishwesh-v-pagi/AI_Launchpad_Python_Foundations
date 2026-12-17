
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "data" / "customer_feedback.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "cleaned_feedback.csv"


def clean_feedback():

    df = pd.read_csv(DATA_FILE)

    print("Original records:", len(df))

    # 1. Remove rows without useful review text
    df = df.dropna(subset=["Review", "Summary"])

    # 2. Remove duplicate records
    df = df.drop_duplicates()

    # 3. Convert ratings into numeric values
    df["Rate"] = pd.to_numeric(df["Rate"], errors="coerce")

    # 4. Keep valid ratings between 1 and 5
    df = df[df["Rate"].between(1, 5)]

    # 5. Clean text fields
    for column in ["Review", "Summary", "product_name"]:
        df[column] = df[column].astype(str).str.strip()

    # 6. Remove empty text
    df = df[
        (df["Review"] != "") &
        (df["Summary"] != "") &
        (df["product_name"] != "")
    ]

    # 7. Save cleaned dataset
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nCLEANING COMPLETED")
    print("Remaining records:", len(df))
    print("Removed records:", 205052 - len(df))
    print("Output:", OUTPUT_FILE)

    print("\nCleaned rating distribution:")
    print(df["Rate"].value_counts().sort_index())

    print("\nCleaned sentiment distribution:")
    print(df["Sentiment"].value_counts())


if __name__ == "__main__":
    clean_feedback()
