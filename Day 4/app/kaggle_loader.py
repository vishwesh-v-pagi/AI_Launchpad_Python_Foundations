
import kagglehub
import pandas as pd
from pathlib import Path

# Actual Flipkart Kaggle dataset
DATASET = "niraliivaghani/flipkart-product-customer-reviews-dataset"

print("Connecting to Kaggle...")

# Download into KaggleHub's local cache
dataset_path = Path(kagglehub.dataset_download(DATASET))

print("Dataset retrieved:", dataset_path)

# Locate CSV files
csv_files = list(dataset_path.rglob("*.csv"))

if not csv_files:
    raise FileNotFoundError("No CSV file found in the dataset.")

print("\nAvailable CSV files:")
for index, file in enumerate(csv_files):
    print(index, file.name)

# Load the first CSV
df = pd.read_csv(csv_files[0])

print("\nDATASET CONNECTED SUCCESSFULLY")
print("Shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

print("\nSample records:")
print(df.head(5).to_string())
