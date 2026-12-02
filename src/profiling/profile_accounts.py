import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ACCOUNTS_PATH = PROJECT_ROOT / "data" / "raw" / "accounts.csv"

CUSTOMERS_PATH = PROJECT_ROOT / "data" / "processed" / "customers_clean.csv"

BRANCHES_PATH = PROJECT_ROOT / "data" / "processed" / "branches_clean.csv"

# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

accounts = pd.read_csv(
    ACCOUNTS_PATH,
    dtype={
        "account_id": "string",
        "customer_id": "string",
        "branch_id": "string",
        "account_number": "string",
    },
)

customers = pd.read_csv(CUSTOMERS_PATH, dtype={"customer_id": "string"})

branches = pd.read_csv(BRANCHES_PATH, dtype={"branch_id": "string"})

# Convert dates
accounts["opening_date"] = pd.to_datetime(accounts["opening_date"], errors="coerce")

customers["registration_date"] = pd.to_datetime(
    customers["registration_date"], errors="coerce"
)

# --------------------------------------------------
# 3. DATASET DIMENSIONS
# --------------------------------------------------

print("=" * 60)
print("FINCORE BANK - ACCOUNTS DATA PROFILING")
print("=" * 60)

print("\nDATASET DIMENSIONS")
print(f"Rows: {accounts.shape[0]}")
print(f"Columns: {accounts.shape[1]}")

print("\nCOLUMN NAMES")
print(accounts.columns.tolist())

# --------------------------------------------------
# 4. DATA TYPES
# --------------------------------------------------

print("\nDATA TYPES")
print(accounts.dtypes)

# --------------------------------------------------
# 5. DATASET INFORMATION
# --------------------------------------------------

print("\nDATASET INFORMATION")
accounts.info()

# --------------------------------------------------
# 6. MISSING VALUES
# --------------------------------------------------

print("\nMISSING VALUES")
print(accounts.isnull().sum())

print("\nTOTAL MISSING VALUES")
print(accounts.isnull().sum().sum())

# --------------------------------------------------
# 7. DUPLICATE ANALYSIS
# --------------------------------------------------

print("\nDUPLICATE ANALYSIS")

print("Duplicate account IDs:", accounts["account_id"].duplicated().sum())

print("Duplicate account numbers:", accounts["account_number"].duplicated().sum())

print("Duplicate complete rows:", accounts.duplicated().sum())

# --------------------------------------------------
# 8. ACCOUNT TYPE DISTRIBUTION
# --------------------------------------------------

print("\nACCOUNT TYPE DISTRIBUTION")
print(accounts["account_type"].value_counts())

print("\nACCOUNT TYPE PERCENTAGES")
print(accounts["account_type"].value_counts(normalize=True).mul(100).round(2))

# --------------------------------------------------
# 9. ACCOUNT STATUS DISTRIBUTION
# --------------------------------------------------

print("\nACCOUNT STATUS DISTRIBUTION")
print(accounts["account_status"].value_counts())

print("\nACCOUNT STATUS PERCENTAGES")
print(accounts["account_status"].value_counts(normalize=True).mul(100).round(2))

# --------------------------------------------------
# 10. CURRENCY DISTRIBUTION
# --------------------------------------------------

print("\nCURRENCY DISTRIBUTION")
print(accounts["currency"].value_counts())

# --------------------------------------------------
# 11. BALANCE ANALYSIS
# --------------------------------------------------

print("\nACCOUNT BALANCE STATISTICS")
print(accounts["balance"].describe())

print("\nZERO BALANCE ACCOUNTS")
print((accounts["balance"] == 0).sum())

print("\nNEGATIVE BALANCE ACCOUNTS")
print((accounts["balance"] < 0).sum())

print("\nACCOUNTS WITH BALANCE ABOVE 2 MILLION")
print((accounts["balance"] > 2_000_000).sum())

# --------------------------------------------------
# 12. ACCOUNT RELATIONSHIP ANALYSIS
# --------------------------------------------------

print("\nACCOUNT RELATIONSHIP ANALYSIS")

valid_customer_ids = set(customers["customer_id"])

valid_branch_ids = set(branches["branch_id"])

invalid_customer = ~accounts["customer_id"].isin(valid_customer_ids)

invalid_branch = ~accounts["branch_id"].isin(valid_branch_ids)

print("Accounts with nonexistent customers:", invalid_customer.sum())

print("Accounts with nonexistent branches:", invalid_branch.sum())

print("Unique customers with accounts:", accounts["customer_id"].nunique())

print("Unique branches used:", accounts["branch_id"].nunique())

# --------------------------------------------------
# 13. OPENING DATE VALIDATION
# --------------------------------------------------

print("\nOPENING DATE ANALYSIS")

print("Earliest opening date:", accounts["opening_date"].min())

print("Latest opening date:", accounts["opening_date"].max())

print("Invalid opening dates:", accounts["opening_date"].isna().sum())

future_dates = accounts["opening_date"] > pd.Timestamp.today().normalize()

print("Future opening dates:", future_dates.sum())

# --------------------------------------------------
# 14. CUSTOMER REGISTRATION DATE VALIDATION
# --------------------------------------------------

print("\nCUSTOMER REGISTRATION DATE VALIDATION")

account_customer_dates = accounts[["account_id", "customer_id", "opening_date"]].merge(
    customers[["customer_id", "registration_date"]], on="customer_id", how="left"
)

opening_before_registration = (
    account_customer_dates["opening_date"] < account_customer_dates["registration_date"]
)

print(
    "Accounts opened before customer registration:", opening_before_registration.sum()
)

# --------------------------------------------------
# 15. ACCOUNT STATUS AND BALANCE RULES
# --------------------------------------------------

print("\nBUSINESS RULE VALIDATION")

closed_with_balance = (accounts["account_status"] == "Closed") & (
    accounts["balance"] != 0
)

print("Closed accounts with nonzero balances:", closed_with_balance.sum())

invalid_status = ~accounts["account_status"].isin(["Active", "Dormant", "Closed"])

print("Invalid account statuses:", invalid_status.sum())

invalid_account_type = ~accounts["account_type"].isin(
    ["Savings", "Current", "Fixed Deposit"]
)

print("Invalid account types:", invalid_account_type.sum())

# --------------------------------------------------
# 16. ACCOUNT OPENING YEAR
# --------------------------------------------------

print("\nACCOUNTS OPENED PER YEAR")

print(accounts["opening_date"].dt.year.value_counts().sort_index())

# --------------------------------------------------
# 17. FIRST 10 ACCOUNTS
# --------------------------------------------------

print("\nFIRST 10 ACCOUNTS")
print(accounts.head(10).to_string(index=False))

# --------------------------------------------------
# 18. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 60)
print("ACCOUNTS DATA PROFILING COMPLETED")
print("=" * 60)
