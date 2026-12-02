import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. FILE PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "branches.csv"

PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "branches_clean.csv"

REJECTED_DATA_PATH = PROJECT_ROOT / "data" / "rejected" / "branches_rejected.csv"

# --------------------------------------------------
# 2. VALID VALUES
# --------------------------------------------------

VALID_COUNTIES = {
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
}

VALID_STATUSES = {"Active", "Renovation", "Closed"}

# --------------------------------------------------
# 3. LOAD RAW DATA
# --------------------------------------------------

df = pd.read_csv(RAW_DATA_PATH, dtype={"branch_id": "string", "branch_code": "string"})

print("=" * 60)
print("FINCORE BANK - BRANCH DATA CLEANING")
print("=" * 60)

print(f"\nOriginal records: {len(df)}")

# --------------------------------------------------
# 4. STANDARDIZE TEXT
# --------------------------------------------------

text_columns = ["branch_name", "branch_code", "county", "city", "branch_status"]

for column in text_columns:
    df[column] = (
        df[column].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    )

# Standardize branch codes
df["branch_code"] = df["branch_code"].str.upper()

# Standardize county names
df["county"] = df["county"].str.title()

# Correct apostrophe capitalization
df["county"] = df["county"].replace({"Murang'A": "Murang'a"})

# Standardize city names
df["city"] = df["city"].str.title()

# Preserve the correct Nairobi CBD capitalization
df["city"] = df["city"].replace({"Nairobi Cbd": "Nairobi CBD"})

# Standardize branch statuses
df["branch_status"] = df["branch_status"].str.title()

# --------------------------------------------------
# 5. CONVERT OPENING DATES
# --------------------------------------------------

df["opened_date"] = pd.to_datetime(df["opened_date"], errors="coerce")

# --------------------------------------------------
# 6. CREATE VALIDATION RULES
# --------------------------------------------------

# Required fields must not be empty
required_columns = [
    "branch_id",
    "branch_name",
    "branch_code",
    "county",
    "city",
    "opened_date",
    "branch_status",
]

missing_required = df[required_columns].isna().any(axis=1)

# Empty text values
empty_text = df[text_columns].eq("").any(axis=1)

# Branch ID must contain digits only
invalid_branch_id = ~df["branch_id"].str.match(r"^\d+$", na=False)

# Branch code must follow FCB001 format
invalid_branch_code = ~df["branch_code"].str.match(r"^FCB\d{3}$", na=False)

# County must be one of Kenya's 47 counties
invalid_county = ~df["county"].isin(VALID_COUNTIES)

# Status must be recognized
invalid_status = ~df["branch_status"].isin(VALID_STATUSES)

# Opening date cannot be in the future
future_opening_date = (df["opened_date"] > pd.Timestamp.today().normalize()).fillna(
    False
)

# Duplicate branch IDs
duplicate_branch_id = df["branch_id"].duplicated(keep=False)

# Duplicate branch codes
duplicate_branch_code = df["branch_code"].duplicated(keep=False)

# --------------------------------------------------
# 7. BUILD REJECTION REASONS
# --------------------------------------------------

df["rejection_reason"] = ""

validation_rules = {
    "Missing required field": missing_required,
    "Empty text field": empty_text,
    "Invalid branch ID": invalid_branch_id,
    "Invalid branch code": invalid_branch_code,
    "Invalid county": invalid_county,
    "Invalid branch status": invalid_status,
    "Future opening date": future_opening_date,
    "Duplicate branch ID": duplicate_branch_id,
    "Duplicate branch code": duplicate_branch_code,
}

for reason, condition in validation_rules.items():
    df.loc[condition, "rejection_reason"] += reason + "; "

# --------------------------------------------------
# 8. SEPARATE CLEAN AND REJECTED RECORDS
# --------------------------------------------------

rejected_df = df[df["rejection_reason"] != ""].copy()

clean_df = df[df["rejection_reason"] == ""].copy()

# Remove rejection_reason from the clean dataset
clean_df = clean_df.drop(columns=["rejection_reason"])

# --------------------------------------------------
# 9. SAVE OUTPUTS
# --------------------------------------------------

PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

REJECTED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)

clean_df.to_csv(PROCESSED_DATA_PATH, index=False)

rejected_df.to_csv(REJECTED_DATA_PATH, index=False)

# --------------------------------------------------
# 10. CLEANING SUMMARY
# --------------------------------------------------

print("\nCLEANING SUMMARY")
print("-" * 60)

print(f"Original records: {len(df)}")
print(f"Clean records: {len(clean_df)}")
print(f"Rejected records: {len(rejected_df)}")

if len(df) > 0:
    clean_percentage = len(clean_df) / len(df) * 100
    rejected_percentage = len(rejected_df) / len(df) * 100

    print(f"Clean percentage: {clean_percentage:.2f}%")
    print(f"Rejected percentage: {rejected_percentage:.2f}%")

print("\nREJECTION REASONS")

if rejected_df.empty:
    print("No rejected records.")
else:
    print(
        rejected_df["rejection_reason"]
        .str.rstrip("; ")
        .str.split("; ")
        .explode()
        .value_counts()
    )

print("\nOUTPUT FILES")
print(f"Clean data: {PROCESSED_DATA_PATH}")
print(f"Rejected data: {REJECTED_DATA_PATH}")

print("\nBRANCH DATA CLEANING COMPLETED")
