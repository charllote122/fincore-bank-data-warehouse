import pandas as pd
from pathlib import Path

# ============================================================
# FINCORE BANK - TRANSACTIONS DATA PROFILING
# ============================================================

print("=" * 65)
print("FINCORE BANK - TRANSACTIONS DATA PROFILING")
print("=" * 65)


# ------------------------------------------------------------
# 1. DEFINE PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

TRANSACTIONS_PATH = BASE_DIR / "data" / "raw" / "transactions.csv"
ACCOUNTS_PATH = BASE_DIR / "data" / "processed" / "accounts_clean.csv"


# ------------------------------------------------------------
# 2. LOAD DATASETS
# ------------------------------------------------------------

transactions = pd.read_csv(
    TRANSACTIONS_PATH,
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

print(f"Transactions loaded: {len(transactions):,}")
print(f"Accounts loaded: {len(accounts):,}")


# ------------------------------------------------------------
# 3. STANDARDIZE IDENTIFIER COLUMNS
# ------------------------------------------------------------

# Remove accidental spaces from identifiers.
# Remove a trailing .0 if an account ID was previously
# exported or interpreted as a floating-point number.

transactions["transaction_id"] = transactions["transaction_id"].str.strip()

transactions["account_id"] = transactions["account_id"].str.strip()

transactions["counterparty_account_id"] = (
    transactions["counterparty_account_id"]
    .str.strip()
    .str.replace(r"\.0$", "", regex=True)
)

transactions["transaction_reference"] = transactions[
    "transaction_reference"
].str.strip()

accounts["account_id"] = accounts["account_id"].str.strip()


# ------------------------------------------------------------
# 4. CONVERT DATA TYPES
# ------------------------------------------------------------

transactions["amount"] = pd.to_numeric(transactions["amount"], errors="coerce")

transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"], errors="coerce"
)

accounts["opening_date"] = pd.to_datetime(accounts["opening_date"], errors="coerce")

print("\nDATA DIMENSIONS")
print("-" * 65)

print(f"Rows: {transactions.shape[0]:,}")
print(f"Columns: {transactions.shape[1]}")


# ------------------------------------------------------------
# 5. COLUMN INFORMATION
# ------------------------------------------------------------

print("\nCOLUMN DATA TYPES")
print("-" * 65)

print(transactions.dtypes)


# ------------------------------------------------------------
# 6. MISSING VALUES
# ------------------------------------------------------------

print("\nMISSING VALUES")
print("-" * 65)

missing_values = transactions.isnull().sum()

print(missing_values)

print(f"\nTotal missing values: " f"{missing_values.sum():,}")


# ------------------------------------------------------------
# 7. DUPLICATE CHECKS
# ------------------------------------------------------------

print("\nDUPLICATE CHECKS")
print("-" * 65)

print("Duplicate transaction IDs:", transactions["transaction_id"].duplicated().sum())

print(
    "Duplicate transaction references:",
    transactions["transaction_reference"].duplicated().sum(),
)

print("Duplicate complete rows:", transactions.duplicated().sum())


# ------------------------------------------------------------
# 8. TRANSACTION TYPE DISTRIBUTION
# ------------------------------------------------------------

print("\nTRANSACTION TYPE DISTRIBUTION")
print("-" * 65)

print(transactions["transaction_type"].value_counts(dropna=False))


# ------------------------------------------------------------
# 9. TRANSACTION STATUS DISTRIBUTION
# ------------------------------------------------------------

print("\nTRANSACTION STATUS DISTRIBUTION")
print("-" * 65)

print(transactions["transaction_status"].value_counts(dropna=False))


# ------------------------------------------------------------
# 10. TRANSACTION CHANNEL DISTRIBUTION
# ------------------------------------------------------------

print("\nTRANSACTION CHANNEL DISTRIBUTION")
print("-" * 65)

print(transactions["channel"].value_counts(dropna=False))


# ------------------------------------------------------------
# 11. CURRENCY DISTRIBUTION
# ------------------------------------------------------------

print("\nCURRENCY DISTRIBUTION")
print("-" * 65)

print(transactions["currency"].value_counts(dropna=False))


# ------------------------------------------------------------
# 12. TRANSACTION AMOUNT ANALYSIS
# ------------------------------------------------------------

print("\nTRANSACTION AMOUNT ANALYSIS")
print("-" * 65)

print(transactions["amount"].describe())

print("\nZero amount transactions:", (transactions["amount"] == 0).sum())

print("Negative amount transactions:", (transactions["amount"] < 0).sum())

print("Transactions above 250,000:", (transactions["amount"] > 250000).sum())


# ------------------------------------------------------------
# 13. SOURCE ACCOUNT VALIDATION
# ------------------------------------------------------------

print("\nSOURCE ACCOUNT VALIDATION")
print("-" * 65)

valid_account_ids = set(accounts["account_id"].dropna())

invalid_source_accounts = transactions[
    ~transactions["account_id"].isin(valid_account_ids)
]

print("Transactions with nonexistent source accounts:", len(invalid_source_accounts))


# ------------------------------------------------------------
# 14. COUNTERPARTY ACCOUNT VALIDATION
# ------------------------------------------------------------

print("\nCOUNTERPARTY ACCOUNT VALIDATION")
print("-" * 65)

transfers = transactions[transactions["transaction_type"] == "Transfer"]

non_transfers = transactions[transactions["transaction_type"] != "Transfer"]

# Transfers must have a counterparty account.

transfers_without_counterparty = transfers[transfers["counterparty_account_id"].isna()]

# Non-transfer transactions should not have counterparties.

non_transfers_with_counterparty = non_transfers[
    non_transfers["counterparty_account_id"].notna()
]

# Check whether transfer counterparties exist in accounts.

transfers_with_counterparty = transfers[transfers["counterparty_account_id"].notna()]

invalid_counterparties = transfers_with_counterparty[
    ~transfers_with_counterparty["counterparty_account_id"].isin(valid_account_ids)
]

# A transfer should not have the same source and destination account.

same_account_transfers = transfers[
    transfers["account_id"] == transfers["counterparty_account_id"]
]

print("Transfers without counterparties:", len(transfers_without_counterparty))

print(
    "Non-transfer transactions with counterparties:",
    len(non_transfers_with_counterparty),
)

print("Nonexistent counterparty accounts:", len(invalid_counterparties))

print("Transfers involving the same account:", len(same_account_transfers))


# ------------------------------------------------------------
# 15. TRANSACTION DATE VALIDATION
# ------------------------------------------------------------

print("\nTRANSACTION DATE VALIDATION")
print("-" * 65)

print("Earliest transaction:", transactions["transaction_date"].min())

print("Latest transaction:", transactions["transaction_date"].max())

print("Invalid transaction dates:", transactions["transaction_date"].isna().sum())

# Compare against the current date AND time.
# Do not normalize to midnight.

future_transactions = transactions[
    transactions["transaction_date"] > pd.Timestamp.now()
]

print("Future transactions:", len(future_transactions))


# ------------------------------------------------------------
# 16. TRANSACTIONS BEFORE ACCOUNT OPENING
# ------------------------------------------------------------

print("\nACCOUNT OPENING DATE VALIDATION")
print("-" * 65)

# Attach the opening date belonging to each source account.

transactions_with_accounts = transactions.merge(
    accounts[["account_id", "opening_date"]], on="account_id", how="left"
)

transactions_before_opening = transactions_with_accounts[
    transactions_with_accounts["transaction_date"]
    < transactions_with_accounts["opening_date"]
]

print("Transactions before account opening:", len(transactions_before_opening))


# ------------------------------------------------------------
# 17. VALID CATEGORY CHECKS
# ------------------------------------------------------------

print("\nINVALID CATEGORY CHECKS")
print("-" * 65)

valid_types = ["Deposit", "Withdrawal", "Transfer"]

valid_statuses = ["Successful", "Failed", "Pending"]

valid_channels = ["Mobile Banking", "ATM", "Branch", "Internet Banking", "Agent"]

invalid_types = transactions[~transactions["transaction_type"].isin(valid_types)]

invalid_statuses = transactions[
    ~transactions["transaction_status"].isin(valid_statuses)
]

invalid_channels = transactions[~transactions["channel"].isin(valid_channels)]

invalid_currency = transactions[transactions["currency"] != "KES"]

print("Invalid transaction types:", len(invalid_types))
print("Invalid transaction statuses:", len(invalid_statuses))
print("Invalid transaction channels:", len(invalid_channels))
print("Invalid currencies:", len(invalid_currency))


# ------------------------------------------------------------
# 18. YEARLY TRANSACTION ANALYSIS
# ------------------------------------------------------------

print("\nYEARLY TRANSACTION COUNTS")
print("-" * 65)

yearly_transactions = (
    transactions.dropna(subset=["transaction_date"])
    .groupby(transactions["transaction_date"].dt.year)
    .size()
)

print(yearly_transactions)


# ------------------------------------------------------------
# 19. AMOUNT BY TRANSACTION TYPE
# ------------------------------------------------------------

print("\nTRANSACTION AMOUNT BY TYPE")
print("-" * 65)

print(transactions.groupby("transaction_type")["amount"].agg(["count", "sum", "mean"]))


# ------------------------------------------------------------
# 20. AMOUNT BY TRANSACTION STATUS
# ------------------------------------------------------------

print("\nTRANSACTION AMOUNT BY STATUS")
print("-" * 65)

print(
    transactions.groupby("transaction_status")["amount"].agg(["count", "sum", "mean"])
)


# ------------------------------------------------------------
# 21. FIRST 10 TRANSACTIONS
# ------------------------------------------------------------

print("\nFIRST 10 TRANSACTIONS")
print("-" * 65)

print(transactions.head(10).to_string(index=False))


# ------------------------------------------------------------
# 22. FINAL PROFILING SUMMARY
# ------------------------------------------------------------

print("\nFINAL PROFILING SUMMARY")
print("=" * 65)

print(f"Total transactions: {len(transactions):,}")

print("Unique transaction IDs:", transactions["transaction_id"].nunique())

print("Unique transaction references:", transactions["transaction_reference"].nunique())

print("Total transfer transactions:", len(transfers))

print("Total non-transfer transactions:", len(non_transfers))

print("Transactions with missing source accounts:", len(invalid_source_accounts))

print("Transactions with invalid counterparties:", len(invalid_counterparties))

print("Transactions with future dates:", len(future_transactions))

print("=" * 65)
print("TRANSACTIONS DATA PROFILING COMPLETED")
print("=" * 65)
