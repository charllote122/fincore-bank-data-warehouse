import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "raw" / "branches.csv"


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(DATA_PATH, dtype={"branch_id": "string", "branch_code": "string"})

# Convert opened_date into a datetime column.
df["opened_date"] = pd.to_datetime(df["opened_date"], errors="coerce")


# --------------------------------------------------
# 3. BASIC DATASET INFORMATION
# --------------------------------------------------

print("=" * 60)
print("FINCORE BANK - BRANCH DATA PROFILING")
print("=" * 60)

print("\nDATASET DIMENSIONS")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\nCOLUMN NAMES")
print(df.columns.tolist())

print("\nDATA TYPES")
print(df.dtypes)

print("\nDATASET INFORMATION")
df.info()


# --------------------------------------------------
# 4. MISSING VALUE ANALYSIS
# --------------------------------------------------

print("\nMISSING VALUES")
print(df.isnull().sum())

print("\nTOTAL MISSING VALUES:", df.isnull().sum().sum())


# --------------------------------------------------
# 5. DUPLICATE ANALYSIS
# --------------------------------------------------

print("\nDUPLICATE ANALYSIS")

print("Duplicate branch IDs:", df["branch_id"].duplicated().sum())

print("Duplicate branch codes:", df["branch_code"].duplicated().sum())

print("Duplicate complete rows:", df.duplicated().sum())


# --------------------------------------------------
# 6. BRANCH STATUS ANALYSIS
# --------------------------------------------------

print("\nBRANCH STATUS DISTRIBUTION")

print(df["branch_status"].value_counts())

print("\nBRANCH STATUS PERCENTAGES")

print(df["branch_status"].value_counts(normalize=True) * 100)


# --------------------------------------------------
# 7. COUNTY ANALYSIS
# --------------------------------------------------

print("\nBRANCHES PER COUNTY")

print(df["county"].value_counts().sort_values(ascending=False))

print("\nTOTAL COUNTIES:", df["county"].nunique())


# --------------------------------------------------
# 8. CITY ANALYSIS
# --------------------------------------------------

print("\nBRANCHES PER CITY")

print(df["city"].value_counts())


# --------------------------------------------------
# 9. BRANCH OPENING DATE ANALYSIS
# --------------------------------------------------

print("\nBRANCH OPENING DATE RANGE")

print("Earliest:", df["opened_date"].min())
print("Latest:", df["opened_date"].max())

print("\nBRANCHES OPENED PER YEAR")

print(df["opened_date"].dt.year.value_counts().sort_index())


# --------------------------------------------------
# 10. BUSINESS RULE VALIDATION
# --------------------------------------------------

print("\nDATA QUALITY CHECKS")

valid_statuses = ["Active", "Renovation", "Closed"]

print("Invalid branch statuses:", (~df["branch_status"].isin(valid_statuses)).sum())

print("Missing branch names:", df["branch_name"].isna().sum())

print("Missing branch codes:", df["branch_code"].isna().sum())

print("Invalid opening dates:", df["opened_date"].isna().sum())

print(
    "Branches with future opening dates:",
    (df["opened_date"] > pd.Timestamp.today()).sum(),
)


# --------------------------------------------------
# 11. FIRST RECORDS
# --------------------------------------------------

print("\nFIRST 10 BRANCHES")

print(df.head(10))


# --------------------------------------------------
# 12. PROFILING COMPLETED
# --------------------------------------------------

print("\nBRANCH DATA PROFILING COMPLETED")
