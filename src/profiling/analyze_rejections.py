import pandas as pd
from pathlib import Path

# Locate project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Rejected records location
REJECTED_PATH = BASE_DIR / "data" / "rejected" / "customers_rejected.csv"

# Load rejected records
df = pd.read_csv(REJECTED_PATH)

print("=" * 60)
print("FINCORE BANK - REJECTION ANALYSIS")
print("=" * 60)

print("\nTotal rejected records:", len(df))

# Count individual rejection reasons
reason_counts = df["rejection_reason"].dropna().str.split("; ").explode().value_counts()

print("\nREJECTION REASONS")
print(reason_counts)

# Calculate rejection reason percentages
print("\nREJECTION REASON PERCENTAGES")

reason_percentages = (reason_counts / len(df) * 100).round(2)

print(reason_percentages)

# Show sample rejected records
print("\nFIRST 10 REJECTED RECORDS")

print(
    df[
        [
            "customer_id",
            "email",
            "phone",
            "county",
            "customer_status",
            "rejection_reason",
        ]
    ]
    .head(10)
    .to_string(index=False)
)

print("\nREJECTION ANALYSIS COMPLETED")
