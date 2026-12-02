import random
import pandas as pd
from pathlib import Path
from datetime import date, timedelta

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

CUSTOMERS_PATH = BASE_DIR / "data" / "processed" / "customers_clean.csv"

BRANCHES_PATH = BASE_DIR / "data" / "raw" / "branches.csv"

OUTPUT_PATH = BASE_DIR / "data" / "raw" / "accounts.csv"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. RANDOM SEED
# --------------------------------------------------

random.seed(42)


# --------------------------------------------------
# 3. CHECK INPUT FILES
# --------------------------------------------------

if not CUSTOMERS_PATH.exists():
    raise FileNotFoundError(
        "Clean customers dataset not found. "
        "Complete and verify the customer cleaning pipeline first."
    )

if not BRANCHES_PATH.exists():
    raise FileNotFoundError("Branches dataset not found. " "Generate branches first.")


# --------------------------------------------------
# 4. LOAD CUSTOMERS AND BRANCHES
# --------------------------------------------------

customers = pd.read_csv(CUSTOMERS_PATH, dtype={"customer_id": "string"})

branches = pd.read_csv(BRANCHES_PATH)


if customers.empty:
    raise ValueError("Customers dataset is empty.")

if branches.empty:
    raise ValueError("Branches dataset is empty.")

customers["registration_date"] = pd.to_datetime(
    customers["registration_date"], errors="coerce"
)

if customers["registration_date"].isna().any():
    raise ValueError("Some customers have invalid registration dates.")


# --------------------------------------------------
# 5. PREPARE CUSTOMER RECORDS
# --------------------------------------------------

customer_records = customers[["customer_id", "registration_date"]].to_dict("records")

branch_ids = branches["branch_id"].tolist()

today = date.today()


# --------------------------------------------------
# 6. ACCOUNT CONFIGURATION
# --------------------------------------------------

TOTAL_ACCOUNTS = 15000

ACCOUNT_TYPES = ["Savings", "Current", "Fixed Deposit"]

ACCOUNT_TYPE_WEIGHTS = [65, 25, 10]

ACCOUNT_STATUSES = ["Active", "Dormant", "Closed"]

ACCOUNT_STATUS_WEIGHTS = [85, 10, 5]


# --------------------------------------------------
# 7. SELECT ACCOUNT OWNERS
# --------------------------------------------------

# Give every customer one account first.

account_owners = customer_records.copy()

# Add another 5,000 accounts to randomly selected customers.

additional_accounts = random.choices(
    customer_records, k=TOTAL_ACCOUNTS - len(customer_records)
)

account_owners.extend(additional_accounts)

random.shuffle(account_owners)


# --------------------------------------------------
# 8. GENERATE ACCOUNTS
# --------------------------------------------------

accounts = []

for index, customer in enumerate(account_owners, start=1):

    account_id = 500000 + index

    customer_id = customer["customer_id"]

    registration_date = customer["registration_date"].date()

    # An account cannot open before its customer's registration.
    available_days = (today - registration_date).days

    opening_date = registration_date + timedelta(days=random.randint(0, available_days))

    account_type = random.choices(ACCOUNT_TYPES, weights=ACCOUNT_TYPE_WEIGHTS, k=1)[0]

    account_status = random.choices(
        ACCOUNT_STATUSES, weights=ACCOUNT_STATUS_WEIGHTS, k=1
    )[0]

    branch_id = random.choice(branch_ids)

    balance = round(random.uniform(500, 2000000), 2)

    # Closed accounts have a zero current balance in this simulation.
    if account_status == "Closed":
        balance = 0.00

    account_number = f"FCB{account_id:012d}"

    accounts.append(
        {
            "account_id": account_id,
            "customer_id": customer_id,
            "branch_id": branch_id,
            "account_number": account_number,
            "account_type": account_type,
            "currency": "KES",
            "opening_date": opening_date,
            "balance": balance,
            "account_status": account_status,
        }
    )


# --------------------------------------------------
# 9. CREATE DATAFRAME
# --------------------------------------------------

df = pd.DataFrame(accounts)


# --------------------------------------------------
# 10. VALIDATE GENERATED DATA
# --------------------------------------------------

assert len(df) == TOTAL_ACCOUNTS

assert df["account_id"].is_unique

assert df["account_number"].is_unique

assert df["customer_id"].isin(customers["customer_id"]).all()

assert df["branch_id"].isin(branches["branch_id"]).all()

assert (df["balance"] >= 0).all()


# --------------------------------------------------
# 11. SAVE DATASET
# --------------------------------------------------

df.to_csv(OUTPUT_PATH, index=False)


# --------------------------------------------------
# 12. GENERATION REPORT
# --------------------------------------------------

print("=" * 55)
print("FINCORE BANK - ACCOUNT DATA GENERATION")
print("=" * 55)

print(f"Total accounts: {len(df)}")
print(f"Unique account IDs: {df['account_id'].nunique()}")
print(f"Unique account numbers: {df['account_number'].nunique()}")

print(f"Customers with accounts: {df['customer_id'].nunique()}")

print(f"Branches used: {df['branch_id'].nunique()}")

print("\nACCOUNT TYPE DISTRIBUTION")
print(df["account_type"].value_counts())

print("\nACCOUNT STATUS DISTRIBUTION")
print(df["account_status"].value_counts())

print("\nACCOUNT BALANCE STATISTICS")
print(df["balance"].describe())

print("\nFIRST 5 ACCOUNTS")
print(df.head())

print("\nDATASET LOCATION")
print(OUTPUT_PATH)

print("\nACCOUNT DATA GENERATION COMPLETED")
