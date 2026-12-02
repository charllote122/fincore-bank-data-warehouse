import random
import pandas as pd
from pathlib import Path
from datetime import datetime

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

ACCOUNTS_PATH = BASE_DIR / "data" / "raw" / "accounts.csv"

OUTPUT_PATH = BASE_DIR / "data" / "raw" / "transactions.csv"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. RANDOM SEED
# --------------------------------------------------

random.seed(42)


# --------------------------------------------------
# 3. CONFIGURATION
# --------------------------------------------------

TOTAL_TRANSACTIONS = 100000

TRANSACTION_TYPES = ["Deposit", "Withdrawal", "Transfer"]

TRANSACTION_TYPE_WEIGHTS = [40, 40, 20]

TRANSACTION_STATUSES = ["Successful", "Failed", "Pending"]

TRANSACTION_STATUS_WEIGHTS = [95, 4, 1]

CHANNELS = ["Mobile Banking", "ATM", "Branch", "Internet Banking", "Agent"]


# --------------------------------------------------
# 4. CHECK INPUT FILE
# --------------------------------------------------

if not ACCOUNTS_PATH.exists():
    raise FileNotFoundError("Accounts dataset not found. Generate accounts first.")


# --------------------------------------------------
# 5. LOAD ACCOUNTS
# --------------------------------------------------

accounts_df = pd.read_csv(ACCOUNTS_PATH)

if accounts_df.empty:
    raise ValueError("Accounts dataset is empty.")

accounts_df["opening_date"] = pd.to_datetime(
    accounts_df["opening_date"], errors="coerce"
)

if accounts_df["opening_date"].isna().any():
    raise ValueError("Accounts contain invalid opening dates.")

account_records = accounts_df[["account_id", "opening_date"]].to_dict("records")

account_ids = accounts_df["account_id"].tolist()

if len(account_ids) < 2:
    raise ValueError("At least two accounts are required.")


# --------------------------------------------------
# 6. GENERATE TRANSACTIONS
# --------------------------------------------------

transactions = []

now = datetime.now()

for index in range(1, TOTAL_TRANSACTIONS + 1):

    transaction_id = 9000000 + index

    # Select an account randomly.
    account = random.choice(account_records)

    account_id = account["account_id"]

    opening_date = account["opening_date"].to_pydatetime()

    # Transaction must happen on or after account opening.
    start_timestamp = opening_date.timestamp()
    end_timestamp = now.timestamp()

    transaction_timestamp = random.uniform(start_timestamp, end_timestamp)

    transaction_date = datetime.fromtimestamp(transaction_timestamp)

    transaction_type = random.choices(
        TRANSACTION_TYPES, weights=TRANSACTION_TYPE_WEIGHTS, k=1
    )[0]

    transaction_status = random.choices(
        TRANSACTION_STATUSES, weights=TRANSACTION_STATUS_WEIGHTS, k=1
    )[0]

    channel = random.choice(CHANNELS)

    amount = round(random.uniform(100, 250000), 2)

    # Only transfers have a counterparty account.
    counterparty_account_id = None

    if transaction_type == "Transfer":

        counterparty_account_id = random.choice(account_ids)

        # Prevent transfers to the same account.
        while counterparty_account_id == account_id:
            counterparty_account_id = random.choice(account_ids)

    transaction_reference = f"FCBTXN{transaction_id:012d}"

    transactions.append(
        {
            "transaction_id": transaction_id,
            "account_id": account_id,
            "counterparty_account_id": counterparty_account_id,
            "transaction_reference": transaction_reference,
            "transaction_type": transaction_type,
            "amount": amount,
            "currency": "KES",
            "transaction_date": transaction_date,
            "channel": channel,
            "transaction_status": transaction_status,
        }
    )


# --------------------------------------------------
# 7. CREATE DATAFRAME
# --------------------------------------------------

df = pd.DataFrame(transactions)


# --------------------------------------------------
# 8. VALIDATE GENERATED DATA
# --------------------------------------------------

assert len(df) == TOTAL_TRANSACTIONS

assert df["transaction_id"].is_unique

assert df["transaction_reference"].is_unique

assert (df["amount"] > 0).all()

assert df["account_id"].isin(account_ids).all()

transfer_rows = df["transaction_type"] == "Transfer"

assert df.loc[transfer_rows, "counterparty_account_id"].isin(account_ids).all()

assert (
    df.loc[transfer_rows, "counterparty_account_id"]
    != df.loc[transfer_rows, "account_id"]
).all()

assert df.loc[~transfer_rows, "counterparty_account_id"].isna().all()


# --------------------------------------------------
# 9. SAVE DATASET
# --------------------------------------------------

df.to_csv(OUTPUT_PATH, index=False)


# --------------------------------------------------
# 10. GENERATION REPORT
# --------------------------------------------------

print("=" * 55)
print("FINCORE BANK - TRANSACTION DATA GENERATION")
print("=" * 55)

print(f"Total transactions: {len(df)}")

print(f"Unique transaction IDs: {df['transaction_id'].nunique()}")

print(f"Accounts involved: {df['account_id'].nunique()}")

print("\nTRANSACTION TYPE DISTRIBUTION")
print(df["transaction_type"].value_counts())

print("\nTRANSACTION STATUS DISTRIBUTION")
print(df["transaction_status"].value_counts())

print("\nTRANSACTION CHANNEL DISTRIBUTION")
print(df["channel"].value_counts())

print("\nTRANSACTION AMOUNT STATISTICS")
print(df["amount"].describe())

print("\nFIRST 5 TRANSACTIONS")
print(df.head())

print("\nDATASET LOCATION")
print(OUTPUT_PATH)

print("\nTRANSACTION DATA GENERATION COMPLETED")
