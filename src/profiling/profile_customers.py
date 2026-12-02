import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "raw" / "customers.csv"

df = pd.read_csv(DATA_PATH, dtype={"phone": "string"})

print("=" * 60)
print("FINCORE BANK - CUSTOMER DATA PROFILE")
print("=" * 60)


# --------------------------------------------------
# 2. DATASET STRUCTURE
# --------------------------------------------------

print("\n1. DATASET STRUCTURE")

print("Dataset shape:", df.shape)
print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nColumn names:")
print(df.columns.tolist())

print("\nData types:")
print(df.dtypes)

print("\nDataset information:")
df.info()


# --------------------------------------------------
# 3. MISSING VALUE ANALYSIS
# --------------------------------------------------

print("\n2. MISSING VALUE ANALYSIS")

print(df.isnull().sum())

missing_percentage = (df.isnull().sum() / len(df)) * 100

print("\nMissing value percentages:")
print(missing_percentage)


# --------------------------------------------------
# 4. DUPLICATE ANALYSIS
# --------------------------------------------------

print("\n3. DUPLICATE ANALYSIS")

print("Duplicate customer IDs:", df["customer_id"].duplicated().sum())

print("Duplicate emails:", df["email"].duplicated().sum())

print("Duplicate complete rows:", df.duplicated().sum())


# --------------------------------------------------
# 5. CATEGORICAL ANALYSIS
# --------------------------------------------------

print("\n4. CATEGORICAL ANALYSIS")

for column in ["gender", "county", "city", "customer_status"]:
    print(f"\n{column.upper()} DISTRIBUTION")
    print(df[column].value_counts())


# --------------------------------------------------
# 6. DATE CONVERSION
# --------------------------------------------------

print("\n5. DATE ANALYSIS")

df["registration_date"] = pd.to_datetime(df["registration_date"], errors="coerce")

df["date_of_birth"] = pd.to_datetime(df["date_of_birth"], errors="coerce")

print("Earliest registration:", df["registration_date"].min())

print("Latest registration:", df["registration_date"].max())


# --------------------------------------------------
# 7. REGISTRATION TRENDS
# --------------------------------------------------

print("\n6. REGISTRATION TRENDS")

df["registration_year"] = df["registration_date"].dt.year

print(df["registration_year"].value_counts().sort_index())


# --------------------------------------------------
# 8. DATA QUALITY CHECKS
# --------------------------------------------------

print("\n7. DATA QUALITY CHECKS")

valid_statuses = ["Active", "Inactive"]

invalid_statuses = df[~df["customer_status"].isin(valid_statuses)]

print("Invalid customer statuses:", len(invalid_statuses))

print("Missing registration dates:", df["registration_date"].isna().sum())

print("Missing dates of birth:", df["date_of_birth"].isna().sum())

future_registrations = df[df["registration_date"] > pd.Timestamp.today().normalize()]

print("Future registration dates:", len(future_registrations))

invalid_birth_dates = df[df["date_of_birth"] > df["registration_date"]]

print("Birth dates after registration:", len(invalid_birth_dates))


# --------------------------------------------------
# 9. AGE VALIDATION
# --------------------------------------------------

age = df["registration_date"].dt.year - df["date_of_birth"].dt.year

birthday_not_reached = (
    df["registration_date"].dt.month < df["date_of_birth"].dt.month
) | (
    (df["registration_date"].dt.month == df["date_of_birth"].dt.month)
    & (df["registration_date"].dt.day < df["date_of_birth"].dt.day)
)

df["age_at_registration"] = age - birthday_not_reached.astype(int)

invalid_ages = df[(df["age_at_registration"] < 18) | (df["age_at_registration"] > 85)]

print("Customers outside expected age range:", len(invalid_ages))


# --------------------------------------------------
# 10. COUNTY COVERAGE
# --------------------------------------------------

print("\n8. COUNTY COVERAGE")

print("Number of counties:", df["county"].nunique())

print("\nCustomer count by county:")
print(df["county"].value_counts().sort_index())


print("\n" + "=" * 60)
print("CUSTOMER DATA PROFILING COMPLETED")
print("=" * 60)
