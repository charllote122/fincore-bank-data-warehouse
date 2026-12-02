import random
import pandas as pd
from pathlib import Path
from datetime import date, timedelta

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

OUTPUT_PATH = BASE_DIR / "data" / "raw" / "branches.csv"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. RANDOM SEED
# --------------------------------------------------

random.seed(42)


# --------------------------------------------------
# 3. BRANCH INFORMATION
# --------------------------------------------------

branch_locations = [
    ("Kabarnet", "Baringo"),
    ("Bomet", "Bomet"),
    ("Bungoma", "Bungoma"),
    ("Busia", "Busia"),
    ("Iten", "Elgeyo-Marakwet"),
    ("Embu", "Embu"),
    ("Garissa", "Garissa"),
    ("Homa Bay", "Homa Bay"),
    ("Isiolo", "Isiolo"),
    ("Kajiado", "Kajiado"),
    ("Kakamega", "Kakamega"),
    ("Kericho", "Kericho"),
    ("Kiambu", "Kiambu"),
    ("Kilifi", "Kilifi"),
    ("Kerugoya", "Kirinyaga"),
    ("Kisii", "Kisii"),
    ("Kisumu", "Kisumu"),
    ("Kitui", "Kitui"),
    ("Kwale", "Kwale"),
    ("Nanyuki", "Laikipia"),
    ("Lamu", "Lamu"),
    ("Machakos", "Machakos"),
    ("Wote", "Makueni"),
    ("Mandera", "Mandera"),
    ("Marsabit", "Marsabit"),
    ("Meru", "Meru"),
    ("Migori", "Migori"),
    ("Mombasa", "Mombasa"),
    ("Murang'a", "Murang'a"),
    ("Nairobi CBD", "Nairobi"),
    ("Nakuru", "Nakuru"),
    ("Kapsabet", "Nandi"),
    ("Narok", "Narok"),
    ("Nyamira", "Nyamira"),
    ("Ol Kalou", "Nyandarua"),
    ("Nyeri", "Nyeri"),
    ("Maralal", "Samburu"),
    ("Siaya", "Siaya"),
    ("Voi", "Taita-Taveta"),
    ("Hola", "Tana River"),
    ("Chuka", "Tharaka-Nithi"),
    ("Kitale", "Trans Nzoia"),
    ("Lodwar", "Turkana"),
    ("Eldoret", "Uasin Gishu"),
    ("Vihiga", "Vihiga"),
    ("Wajir", "Wajir"),
    ("Kapenguria", "West Pokot"),
    # Three additional Nairobi branches
    ("Westlands", "Nairobi"),
    ("Eastleigh", "Nairobi"),
    ("Karen", "Nairobi"),
]


# --------------------------------------------------
# 4. GENERATE BRANCH RECORDS
# --------------------------------------------------

branches = []

start_date = date(2010, 1, 1)
end_date = date(2024, 12, 31)

for index, (city, county) in enumerate(branch_locations, start=1):

    branch_id = 1000 + index

    branch_name = f"FinCore Bank {city}"

    branch_code = f"FCB{index:03d}"

    days_between = (end_date - start_date).days

    opened_date = start_date + timedelta(days=random.randint(0, days_between))

    branches.append(
        {
            "branch_id": branch_id,
            "branch_name": branch_name,
            "branch_code": branch_code,
            "county": county,
            "city": city,
            "opened_date": opened_date,
            "branch_status": random.choices(
                ["Active", "Renovation", "Closed"], weights=[94, 4, 2], k=1
            )[0],
        }
    )


# --------------------------------------------------
# 5. CREATE DATAFRAME
# --------------------------------------------------

df = pd.DataFrame(branches)


# --------------------------------------------------
# 6. VALIDATE GENERATED DATA
# --------------------------------------------------

assert len(df) == 50
assert df["branch_id"].is_unique
assert df["branch_code"].is_unique
assert df["county"].nunique() == 47


# --------------------------------------------------
# 7. SAVE DATASET
# --------------------------------------------------

df.to_csv(OUTPUT_PATH, index=False)


# --------------------------------------------------
# 8. GENERATION REPORT
# --------------------------------------------------

print("=" * 55)
print("FINCORE BANK - BRANCH DATA GENERATION")
print("=" * 55)

print(f"Total branches: {len(df)}")
print(f"Total counties: {df['county'].nunique()}")
print(f"Unique branch IDs: {df['branch_id'].nunique()}")
print(f"Unique branch codes: {df['branch_code'].nunique()}")

print("\nBRANCH STATUS DISTRIBUTION")
print(df["branch_status"].value_counts())

print("\nFIRST 5 BRANCHES")
print(df.head())

print("\nDATASET LOCATION")
print(OUTPUT_PATH)

print("\nBRANCH DATA GENERATION COMPLETED")
