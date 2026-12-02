import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "accounts.csv"

CUSTOMERS_PATH = PROJECT_ROOT / "data" / "processed" / "customers_clean.csv"

BRANCHES_PATH = PROJECT_ROOT / "data" / "processed" / "branches_clean.csv"

PROCESSED_PATH = PROJECT_ROOT / "data" / "processed" / "accounts_clean.csv"

REJECTED_PATH = PROJECT_ROOT / "data" / "rejected" / "accounts_rejected.csv"

# --------------------------------------------------
# 2. VALID VALUES
# --------------------------------------------------

VALID_ACCOUNT_TYPES = {"Savings", "Current", "Fixed Deposit"}

VALID_ACCOUNT_STATUSES = {"Active", "Dormant", "Closed"}

VALID_CURRENCIES = {"KES"}

# --------------------------------------------------
# 3. LOAD DATASETS
# --------------------------------------------------

accounts = pd.read_csv(
    RAW_DATA_PATH,
    dtype={
        "account_id": "string",
        "customer_id": "string",
        "branch_id": "string",
        "account_number": "string",
    },
)

customers = pd.read_csv(
    CUSTOMERS_PATH, dtype={"customer_id": "string"}, parse_dates=["registration_date"]
)

branches = pd.read_csv(BRANCHES_PATH, dtype={"branch_id": "string"})

print("=" * 60)
print("FINCORE BANK - ACCOUNTS DATA CLEANING")
print("=" * 60)

print(f"\nOriginal records: {len(accounts)}")

# --------------------------------------------------
# 4. STANDARDIZE TEXT COLUMNS
# --------------------------------------------------

text_columns = [
    "account_id",
    "customer_id",
    "branch_id",
    "account_number",
    "account_type",
    "currency",
    "account_status",
]

for column in text_columns:
    accounts[column] = (
        accounts[column]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

# Standardize capitalization
accounts["account_type"] = accounts["account_type"].str.title()

accounts["account_status"] = accounts["account_status"].str.title()

accounts["currency"] = accounts["currency"].str.upper()

accounts["account_number"] = accounts["account_number"].str.upper()

# --------------------------------------------------
# 5. CONVERT DATA TYPES
# --------------------------------------------------

accounts["opening_date"] = pd.to_datetime(accounts["opening_date"], errors="coerce")

accounts["balance"] = pd.to_numeric(accounts["balance"], errors="coerce")

# --------------------------------------------------
# 6. CHECK REQUIRED FIELDS
# --------------------------------------------------

required_columns = [
    "account_id",
    "customer_id",
    "branch_id",
    "account_number",
    "account_type",
    "currency",
    "opening_date",
    "balance",
    "account_status",
]

missing_required = accounts[required_columns].isna().any(axis=1)

empty_text = accounts[text_columns].eq("").any(axis=1)

# --------------------------------------------------
# 7. VALIDATE IDENTIFIERS
# --------------------------------------------------

invalid_account_id = ~accounts["account_id"].str.fullmatch(r"\d+", na=False)

invalid_account_number = ~accounts["account_number"].str.fullmatch(
    r"FCB\d{12}", na=False
)

# --------------------------------------------------
# 8. VALIDATE ACCOUNT TYPES AND STATUSES
# --------------------------------------------------

invalid_account_type = ~accounts["account_type"].isin(VALID_ACCOUNT_TYPES)

invalid_account_status = ~accounts["account_status"].isin(VALID_ACCOUNT_STATUSES)

invalid_currency = ~accounts["currency"].isin(VALID_CURRENCIES)

# --------------------------------------------------
# 9. VALIDATE ACCOUNT BALANCES
# --------------------------------------------------

negative_balance = accounts["balance"] < 0

balance_above_limit = accounts["balance"] > 2_000_000

# This limit matches the synthetic data generator.
# It is not a universal banking rule.

# --------------------------------------------------
# 10. CHECK DUPLICATE IDENTIFIERS
# --------------------------------------------------

duplicate_account_id = accounts["account_id"].duplicated(keep=False)

duplicate_account_number = accounts["account_number"].duplicated(keep=False)

# --------------------------------------------------
# 11. CHECK CUSTOMER REFERENCES
# --------------------------------------------------

valid_customer_ids = set(customers["customer_id"])

invalid_customer = ~accounts["customer_id"].isin(valid_customer_ids)

# --------------------------------------------------
# 12. CHECK BRANCH REFERENCES
# --------------------------------------------------

valid_branch_ids = set(branches["branch_id"])

invalid_branch = ~accounts["branch_id"].isin(valid_branch_ids)

# --------------------------------------------------
# 13. CHECK OPENING DATES
# --------------------------------------------------

future_opening_date = (
    accounts["opening_date"] > pd.Timestamp.today().normalize()
).fillna(False)

# --------------------------------------------------
# 14. CHECK CUSTOMER REGISTRATION DATES
# --------------------------------------------------

account_dates = accounts[["customer_id", "opening_date"]].merge(
    customers[["customer_id", "registration_date"]], on="customer_id", how="left"
)

opening_before_registration = (
    account_dates["opening_date"] < account_dates["registration_date"]
).fillna(False)

# The merge preserves the original row order and count.
# The result aligns with accounts by row position.

# --------------------------------------------------
# 15. CHECK CLOSED ACCOUNT BALANCES
# --------------------------------------------------

closed_with_balance = (
    (accounts["account_status"] == "Closed") & (accounts["balance"] != 0)
).fillna(False)

# --------------------------------------------------
# 16. BUILD REJECTION REASONS
# --------------------------------------------------

accounts["rejection_reason"] = ""

validation_rules = {
    "Missing required field": missing_required,
    "Empty text field": empty_text,
    "Invalid account ID": invalid_account_id,
    "Invalid account number": invalid_account_number,
    "Invalid account type": invalid_account_type,
    "Invalid account status": invalid_account_status,
    "Invalid currency": invalid_currency,
    "Negative balance": negative_balance,
    "Balance above 2 million": balance_above_limit,
    "Duplicate account ID": duplicate_account_id,
    "Duplicate account number": duplicate_account_number,
    "Nonexistent customer": invalid_customer,
    "Nonexistent branch": invalid_branch,
    "Future opening date": future_opening_date,
    "Opened before customer registration": opening_before_registration,
    "Closed account with nonzero balance": closed_with_balance,
}

for reason, condition in validation_rules.items():
    accounts.loc[condition, "rejection_reason"] += reason + "; "

# --------------------------------------------------
# 17. SEPARATE CLEAN AND REJECTED RECORDS
# --------------------------------------------------

rejected_df = accounts[accounts["rejection_reason"] != ""].copy()

clean_df = accounts[accounts["rejection_reason"] == ""].copy()

clean_df = clean_df.drop(columns=["rejection_reason"])

# --------------------------------------------------
# 18. SAVE OUTPUT FILES
# --------------------------------------------------

PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)

REJECTED_PATH.parent.mkdir(parents=True, exist_ok=True)

clean_df.to_csv(PROCESSED_PATH, index=False)

rejected_df.to_csv(REJECTED_PATH, index=False)

# --------------------------------------------------
# 19. CLEANING SUMMARY
# --------------------------------------------------

print("\nCLEANING SUMMARY")
print("-" * 60)

print(f"Original records: {len(accounts)}")
print(f"Clean records: {len(clean_df)}")
print(f"Rejected records: {len(rejected_df)}")

if len(accounts) > 0:
    clean_percentage = len(clean_df) / len(accounts) * 100
    rejected_percentage = len(rejected_df) / len(accounts) * 100

    print(f"Clean percentage: {clean_percentage:.2f}%")
    print(f"Rejected percentage: {rejected_percentage:.2f}%")

print("\nREJECTION REASONS")

if rejected_df.empty:
    print("No rejected records.")
else:
    reasons = (
        rejected_df["rejection_reason"]
        .str.rstrip("; ")
        .str.split("; ")
        .explode()
        .value_counts()
    )

    print(reasons)

# --------------------------------------------------
# 20. OUTPUT LOCATIONS
# --------------------------------------------------

print("\nOUTPUT FILES")
print(f"Clean data: {PROCESSED_PATH}")
print(f"Rejected data: {REJECTED_PATH}")

print("\nACCOUNTS DATA CLEANING COMPLETED")
