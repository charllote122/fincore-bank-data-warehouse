import pandas as pd
from pathlib import Path

# ============================================================
# FINCORE BANK - TRANSACTIONS DATA CLEANING
# ============================================================

print("=" * 65)
print("FINCORE BANK - TRANSACTIONS DATA CLEANING")
print("=" * 65)


# ------------------------------------------------------------
# 1. DEFINE PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_PATH = BASE_DIR / "data" / "raw" / "transactions.csv"
ACCOUNTS_PATH = BASE_DIR / "data" / "processed" / "accounts_clean.csv"

PROCESSED_DIR = BASE_DIR / "data" / "processed"
REJECTED_DIR = BASE_DIR / "data" / "rejected"

CLEAN_PATH = PROCESSED_DIR / "transactions_clean.csv"
REJECTED_PATH = REJECTED_DIR / "transactions_rejected.csv"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 2. LOAD DATASETS
# ------------------------------------------------------------

transactions = pd.read_csv(
    RAW_PATH,
    dtype={
        "transaction_id": "string",
        "account_id": "string",
        "counterparty_account_id": "string",
        "transaction_reference": "string",
    },
)

accounts = pd.read_csv(ACCOUNTS_PATH, dtype={"account_id": "string"})

print("\nDATA LOADING")
print("-" * 65)

print(f"Original transactions: {len(transactions):,}")
print(f"Available accounts: {len(accounts):,}")


# ------------------------------------------------------------
# 3. CREATE A WORKING COPY
# ------------------------------------------------------------

df = transactions.copy()

original_records = len(df)


# ------------------------------------------------------------
# 4. STANDARDIZE IDENTIFIERS
# ------------------------------------------------------------

identifier_columns = [
    "transaction_id",
    "account_id",
    "counterparty_account_id",
    "transaction_reference",
]

for column in identifier_columns:
    df[column] = df[column].astype("string").str.strip()

# Remove an accidental decimal suffix from account IDs.
# Example: 505575.0 becomes 505575.

df["account_id"] = df["account_id"].str.replace(r"\.0$", "", regex=True)

df["counterparty_account_id"] = df["counterparty_account_id"].str.replace(
    r"\.0$", "", regex=True
)


# ------------------------------------------------------------
# 5. STANDARDIZE TEXT COLUMNS
# ------------------------------------------------------------

text_columns = ["transaction_type", "currency", "channel", "transaction_status"]

for column in text_columns:
    df[column] = df[column].astype("string").str.strip()

# Standardize transaction category capitalization.

df["transaction_type"] = df["transaction_type"].str.title()

df["transaction_status"] = df["transaction_status"].str.title()

df["channel"] = df["channel"].str.title()
df["channel"] = df["channel"].replace({"Atm": "ATM"})

df["currency"] = df["currency"].str.upper()


# ------------------------------------------------------------
# 6. CONVERT NUMERIC AND DATE COLUMNS
# ------------------------------------------------------------

df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")


# ------------------------------------------------------------
# 7. PREPARE ACCOUNT REFERENCE DATA
# ------------------------------------------------------------

accounts["account_id"] = (
    accounts["account_id"]
    .astype("string")
    .str.strip()
    .str.replace(r"\.0$", "", regex=True)
)

accounts["opening_date"] = pd.to_datetime(accounts["opening_date"], errors="coerce")

valid_account_ids = set(accounts["account_id"].dropna())

# Map each account ID to its opening date.

account_opening_dates = accounts.drop_duplicates(subset=["account_id"]).set_index(
    "account_id"
)["opening_date"]

df["account_opening_date"] = df["account_id"].map(account_opening_dates)


# ------------------------------------------------------------
# 8. INITIALIZE REJECTION REASONS
# ------------------------------------------------------------

rejection_reasons = pd.Series("", index=df.index, dtype="string")


def add_rejection_reason(mask, reason):
    """
    Add a rejection reason to every row matching a condition.

    Multiple reasons can be recorded for one transaction.
    """

    mask = mask.fillna(False)

    existing_reasons = rejection_reasons.loc[mask]

    rejection_reasons.loc[mask] = existing_reasons.apply(
        lambda current: (f"{current}; {reason}" if current else reason)
    )


# ------------------------------------------------------------
# 9. REQUIRED FIELD VALIDATION
# ------------------------------------------------------------

required_columns = [
    "transaction_id",
    "account_id",
    "transaction_reference",
    "transaction_type",
    "amount",
    "currency",
    "transaction_date",
    "channel",
    "transaction_status",
]

for column in required_columns:
    missing_mask = df[column].isna()

    add_rejection_reason(missing_mask, f"Missing {column}")

# Counterparty account ID is intentionally excluded.
# It is required only for transfers.


# ------------------------------------------------------------
# 10. TRANSACTION ID VALIDATION
# ------------------------------------------------------------

invalid_transaction_ids = ~df["transaction_id"].str.fullmatch(r"\d+", na=False)

add_rejection_reason(invalid_transaction_ids, "Invalid transaction ID format")


# ------------------------------------------------------------
# 11. TRANSACTION REFERENCE VALIDATION
# ------------------------------------------------------------

invalid_references = ~df["transaction_reference"].str.fullmatch(
    r"FCBTXN\d{12}", na=False
)

add_rejection_reason(invalid_references, "Invalid transaction reference format")


# ------------------------------------------------------------
# 12. DUPLICATE VALIDATION
# ------------------------------------------------------------

duplicate_transaction_ids = df["transaction_id"].notna() & df[
    "transaction_id"
].duplicated(keep="first")

duplicate_references = df["transaction_reference"].notna() & df[
    "transaction_reference"
].duplicated(keep="first")

add_rejection_reason(duplicate_transaction_ids, "Duplicate transaction ID")

add_rejection_reason(duplicate_references, "Duplicate transaction reference")


# ------------------------------------------------------------
# 13. TRANSACTION TYPE VALIDATION
# ------------------------------------------------------------

valid_transaction_types = ["Deposit", "Withdrawal", "Transfer"]

invalid_types = ~df["transaction_type"].isin(valid_transaction_types)

add_rejection_reason(invalid_types, "Invalid transaction type")


# ------------------------------------------------------------
# 14. TRANSACTION STATUS VALIDATION
# ------------------------------------------------------------

valid_statuses = ["Successful", "Failed", "Pending"]

invalid_statuses = ~df["transaction_status"].isin(valid_statuses)

add_rejection_reason(invalid_statuses, "Invalid transaction status")


# ------------------------------------------------------------
# 15. TRANSACTION CHANNEL VALIDATION
# ------------------------------------------------------------

df["channel"] = df["channel"].replace({"Atm": "ATM"})

valid_channels = ["Mobile Banking", "ATM", "Branch", "Internet Banking", "Agent"]

invalid_channels = ~df["channel"].isin(valid_channels)

add_rejection_reason(invalid_channels, "Invalid transaction channel")


# ------------------------------------------------------------
# 16. CURRENCY VALIDATION
# ------------------------------------------------------------

invalid_currency = df["currency"] != "KES"

add_rejection_reason(invalid_currency, "Unsupported currency")


# ------------------------------------------------------------
# 17. TRANSACTION AMOUNT VALIDATION
# ------------------------------------------------------------

# These limits reflect the synthetic dataset generator:
# minimum amount = KES 100
# maximum amount = KES 250,000

invalid_amount = df["amount"].isna() | (df["amount"] < 100) | (df["amount"] > 250000)

add_rejection_reason(invalid_amount, "Transaction amount outside allowed range")


# ------------------------------------------------------------
# 18. TRANSACTION DATE VALIDATION
# ------------------------------------------------------------

invalid_dates = df["transaction_date"].isna()

add_rejection_reason(invalid_dates, "Invalid transaction date")

future_transactions = df["transaction_date"] > pd.Timestamp.now()

add_rejection_reason(future_transactions, "Future transaction date")


# ------------------------------------------------------------
# 19. SOURCE ACCOUNT VALIDATION
# ------------------------------------------------------------

invalid_source_accounts = df["account_id"].isna() | ~df["account_id"].isin(
    valid_account_ids
)

add_rejection_reason(invalid_source_accounts, "Nonexistent source account")


# ------------------------------------------------------------
# 20. COUNTERPARTY ACCOUNT VALIDATION
# ------------------------------------------------------------

is_transfer = df["transaction_type"] == "Transfer"

# Transfers must have a counterparty.

missing_transfer_counterparty = is_transfer & df["counterparty_account_id"].isna()

add_rejection_reason(
    missing_transfer_counterparty, "Transfer missing counterparty account"
)

# Non-transfer transactions must not have a counterparty.

unexpected_counterparty = ~is_transfer & df["counterparty_account_id"].notna()

add_rejection_reason(
    unexpected_counterparty, "Non-transfer transaction has counterparty account"
)

# Transfer counterparties must exist.

invalid_counterparty = (
    is_transfer
    & df["counterparty_account_id"].notna()
    & ~df["counterparty_account_id"].isin(valid_account_ids)
)

add_rejection_reason(invalid_counterparty, "Nonexistent counterparty account")

# Source and destination accounts must be different.

same_account_transfer = (
    is_transfer
    & df["account_id"].notna()
    & df["counterparty_account_id"].notna()
    & (df["account_id"] == df["counterparty_account_id"])
)

add_rejection_reason(same_account_transfer, "Transfer between the same account")


# ------------------------------------------------------------
# 21. ACCOUNT OPENING DATE VALIDATION
# ------------------------------------------------------------

transactions_before_opening = (
    df["transaction_date"].notna()
    & df["account_opening_date"].notna()
    & (df["transaction_date"] < df["account_opening_date"])
)

add_rejection_reason(transactions_before_opening, "Transaction before account opening")


# ------------------------------------------------------------
# 22. SEPARATE CLEAN AND REJECTED RECORDS
# ------------------------------------------------------------

df["rejection_reason"] = rejection_reasons

rejected_mask = df["rejection_reason"].ne("")

clean_df = df.loc[~rejected_mask].copy()

rejected_df = df.loc[rejected_mask].copy()


# ------------------------------------------------------------
# 23. REMOVE TEMPORARY VALIDATION COLUMNS
# ------------------------------------------------------------

clean_df = clean_df.drop(columns=["account_opening_date", "rejection_reason"])

# Keep the opening date out of rejected data too.
# Rejection reasons remain available for analysis.

rejected_df = rejected_df.drop(columns=["account_opening_date"])


# ------------------------------------------------------------
# 24. SELECT FINAL OUTPUT COLUMNS
# ------------------------------------------------------------

output_columns = [
    "transaction_id",
    "account_id",
    "counterparty_account_id",
    "transaction_reference",
    "transaction_type",
    "amount",
    "currency",
    "transaction_date",
    "channel",
    "transaction_status",
]

clean_df = clean_df[output_columns]

rejected_columns = output_columns + ["rejection_reason"]

rejected_df = rejected_df[rejected_columns]


# ------------------------------------------------------------
# 25. SAVE OUTPUT DATASETS
# ------------------------------------------------------------

clean_df.to_csv(CLEAN_PATH, index=False)

rejected_df.to_csv(REJECTED_PATH, index=False)


# ------------------------------------------------------------
# 26. CLEANING SUMMARY
# ------------------------------------------------------------

clean_count = len(clean_df)
rejected_count = len(rejected_df)

clean_percentage = clean_count / original_records * 100 if original_records > 0 else 0

rejected_percentage = (
    rejected_count / original_records * 100 if original_records > 0 else 0
)

print("\nCLEANING SUMMARY")
print("-" * 65)

print(f"Original records: {original_records:,}")
print(f"Clean records: {clean_count:,}")
print(f"Rejected records: {rejected_count:,}")

print(f"Clean percentage: {clean_percentage:.2f}%")
print(f"Rejected percentage: {rejected_percentage:.2f}%")


# ------------------------------------------------------------
# 27. REJECTION REASON ANALYSIS
# ------------------------------------------------------------

print("\nREJECTION REASONS")
print("-" * 65)

if rejected_count > 0:

    rejection_counts = (
        rejected_df["rejection_reason"].str.split("; ").explode().value_counts()
    )

    print(rejection_counts)

else:

    print("No rejected transactions.")


# ------------------------------------------------------------
# 28. FINAL DATASET VALIDATION
# ------------------------------------------------------------

print("\nFINAL DATASET VALIDATION")
print("-" * 65)

print("Clean transaction IDs unique:", clean_df["transaction_id"].is_unique)

print(
    "Clean transaction references unique:", clean_df["transaction_reference"].is_unique
)

print("Clean source account IDs missing:", clean_df["account_id"].isna().sum())

print("Clean transaction dates missing:", clean_df["transaction_date"].isna().sum())

print("Clean transaction amounts missing:", clean_df["amount"].isna().sum())

print(
    "Clean transfer transactions:", (clean_df["transaction_type"] == "Transfer").sum()
)

print(
    "Clean non-transfer transactions:",
    (clean_df["transaction_type"] != "Transfer").sum(),
)


# ------------------------------------------------------------
# 29. DISPLAY FIRST FIVE CLEAN RECORDS
# ------------------------------------------------------------

print("\nFIRST FIVE CLEAN TRANSACTIONS")
print("-" * 65)

print(clean_df.head(5).to_string(index=False))


# ------------------------------------------------------------
# 30. DISPLAY FIRST FIVE REJECTED RECORDS
# ------------------------------------------------------------

print("\nFIRST FIVE REJECTED TRANSACTIONS")
print("-" * 65)

if rejected_count > 0:

    print(rejected_df.head(5).to_string(index=False))

else:

    print("No rejected records to display.")


# ------------------------------------------------------------
# 31. OUTPUT LOCATIONS
# ------------------------------------------------------------

print("\nOUTPUT FILES")
print("-" * 65)

print(f"Clean dataset: {CLEAN_PATH}")
print(f"Rejected dataset: {REJECTED_PATH}")

print("\n" + "=" * 65)
print("TRANSACTIONS DATA CLEANING COMPLETED")
print("=" * 65)
