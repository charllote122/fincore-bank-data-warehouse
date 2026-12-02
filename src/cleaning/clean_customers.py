import pandas as pd
import re

from pathlib import Path

# ==================================================
# 1. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "customers.csv"

CLEAN_DATA_PATH = BASE_DIR / "data" / "processed" / "customers_clean.csv"

REJECTED_DATA_PATH = BASE_DIR / "data" / "rejected" / "customers_rejected.csv"


# ==================================================
# 2. LOAD RAW DATA
# ==================================================

df = pd.read_csv(RAW_DATA_PATH, dtype={"customer_id": "string", "phone": "string"})

print("=" * 60)
print("FINCORE BANK - CUSTOMER DATA CLEANING")
print("=" * 60)

print("Original records:", len(df))


# ==================================================
# 3. STANDARDIZE TEXT
# ==================================================

text_columns = [
    "first_name",
    "last_name",
    "email",
    "gender",
    "county",
    "city",
    "customer_status",
]

for column in text_columns:
    df[column] = df[column].astype("string").str.strip()

df["email"] = df["email"].str.lower()

df["customer_status"] = df["customer_status"].str.title()

df["gender"] = df["gender"].str.title()

df["county"] = df["county"].str.title()
# Correct apostrophe capitalization in Murang'a
df["county"] = df["county"].replace({"Murang'A": "Murang'a"})

df["city"] = df["city"].str.title()


# ==================================================
# 4. CONVERT DATE COLUMNS
# ==================================================

df["date_of_birth"] = pd.to_datetime(df["date_of_birth"], errors="coerce")

df["registration_date"] = pd.to_datetime(df["registration_date"], errors="coerce")


# ==================================================
# 5. DEFINE ACCEPTED VALUES
# ==================================================

VALID_STATUSES = ["Active", "Inactive"]

VALID_GENDERS = ["Male", "Female", "Prefer Not To Say"]

VALID_COUNTIES = [
    "Baringo",
    "Bomet",
    "Bungoma",
    "Busia",
    "Elgeyo-Marakwet",
    "Embu",
    "Garissa",
    "Homa Bay",
    "Isiolo",
    "Kajiado",
    "Kakamega",
    "Kericho",
    "Kiambu",
    "Kilifi",
    "Kirinyaga",
    "Kisii",
    "Kisumu",
    "Kitui",
    "Kwale",
    "Laikipia",
    "Lamu",
    "Machakos",
    "Makueni",
    "Mandera",
    "Marsabit",
    "Meru",
    "Migori",
    "Mombasa",
    "Murang'a",
    "Nairobi",
    "Nakuru",
    "Nandi",
    "Narok",
    "Nyamira",
    "Nyandarua",
    "Nyeri",
    "Samburu",
    "Siaya",
    "Taita-Taveta",
    "Tana River",
    "Tharaka-Nithi",
    "Trans Nzoia",
    "Turkana",
    "Uasin Gishu",
    "Vihiga",
    "Wajir",
    "West Pokot",
]


# ==================================================
# 6. EMAIL AND PHONE VALIDATION
# ==================================================

EMAIL_PATTERN = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

PHONE_PATTERN = r"^\+2547\d{8}$"

invalid_emails = ~df["email"].str.match(EMAIL_PATTERN, na=False)

invalid_phones = ~df["phone"].str.match(PHONE_PATTERN, na=False)


# ==================================================
# 7. CALCULATE AGE AT REGISTRATION
# ==================================================

age = df["registration_date"].dt.year - df["date_of_birth"].dt.year

birthday_not_reached = (
    df["registration_date"].dt.month < df["date_of_birth"].dt.month
) | (
    (df["registration_date"].dt.month == df["date_of_birth"].dt.month)
    & (df["registration_date"].dt.day < df["date_of_birth"].dt.day)
)

df["age_at_registration"] = age - birthday_not_reached.astype(int)


# ==================================================
# 8. CREATE REJECTION REASONS
# ==================================================

reasons = [[] for _ in range(len(df))]


def add_reason(mask, message):

    for position in range(len(df)):

        if mask.iloc[position]:
            reasons[position].append(message)


# Required fields
required_columns = [
    "customer_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "gender",
    "date_of_birth",
    "registration_date",
    "county",
    "city",
    "customer_status",
]

for column in required_columns:

    missing = df[column].isna() | df[column].astype("string").str.strip().eq("")

    add_reason(missing, f"Missing {column}")


# Email validation
add_reason(invalid_emails, "Invalid email format")


# Phone validation
add_reason(invalid_phones, "Invalid phone format")


# Status validation
add_reason(~df["customer_status"].isin(VALID_STATUSES), "Invalid customer status")


# Gender validation
add_reason(~df["gender"].isin(VALID_GENDERS), "Invalid gender")


# County validation
add_reason(~df["county"].isin(VALID_COUNTIES), "Invalid county")


# Date validation
add_reason(df["registration_date"].isna(), "Invalid registration date")

add_reason(df["date_of_birth"].isna(), "Invalid date of birth")


# Future registration dates
add_reason(
    df["registration_date"] > pd.Timestamp.today().normalize(),
    "Registration date is in the future",
)


# Birth date after registration
add_reason(
    df["date_of_birth"] > df["registration_date"], "Date of birth is after registration"
)


# Age validation
add_reason(
    (df["age_at_registration"] < 18) | (df["age_at_registration"] > 85),
    "Age outside permitted range",
)


# ==================================================
# 9. DUPLICATE VALIDATION
# ==================================================

duplicate_ids = df["customer_id"].duplicated(keep="first")

add_reason(duplicate_ids, "Duplicate customer ID")


duplicate_emails = df["email"].duplicated(keep="first")

add_reason(duplicate_emails, "Duplicate email")


# ==================================================
# 10. SEPARATE CLEAN AND REJECTED DATA
# ==================================================

df["rejection_reason"] = ["; ".join(row_reasons) for row_reasons in reasons]

rejected_df = df[df["rejection_reason"] != ""].copy()

clean_df = df[df["rejection_reason"] == ""].copy()

clean_df = clean_df.drop(columns=["rejection_reason"])


# ==================================================
# 11. SAVE OUTPUT FILES
# ==================================================

CLEAN_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

REJECTED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

clean_df.to_csv(CLEAN_DATA_PATH, index=False)

rejected_df.to_csv(REJECTED_DATA_PATH, index=False)


# ==================================================
# 12. CLEANING SUMMARY
# ==================================================

print("\nCUSTOMER DATA CLEANING SUMMARY")

print("Original records:", len(df))

print("Clean records:", len(clean_df))

print("Rejected records:", len(rejected_df))

print("Reconciliation:", len(clean_df) + len(rejected_df))

print("\nClean file:", CLEAN_DATA_PATH)

print("Rejected file:", REJECTED_DATA_PATH)

print("\nCUSTOMER DATA CLEANING COMPLETED")

print("=" * 60)
