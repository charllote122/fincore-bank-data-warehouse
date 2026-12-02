import pandas as pd
import random

from faker import Faker
from datetime import date, timedelta
from pathlib import Path

# =====================================================
# 1. INITIALIZE FAKER AND RANDOM SEEDS
# =====================================================

fake = Faker()

fake.seed_instance(42)
random.seed(42)


# =====================================================
# 2. DEFINE ALL 47 KENYAN COUNTIES AND THEIR CITIES
# =====================================================

COUNTY_CITIES = {
    "Mombasa": ["Mombasa"],
    "Kwale": ["Kwale", "Ukunda"],
    "Kilifi": ["Kilifi", "Malindi"],
    "Tana River": ["Hola"],
    "Lamu": ["Lamu"],
    "Taita-Taveta": ["Mwatate", "Voi"],
    "Garissa": ["Garissa"],
    "Wajir": ["Wajir"],
    "Mandera": ["Mandera"],
    "Marsabit": ["Marsabit"],
    "Isiolo": ["Isiolo"],
    "Meru": ["Meru"],
    "Tharaka-Nithi": ["Kathwana", "Chuka"],
    "Embu": ["Embu"],
    "Kitui": ["Kitui"],
    "Machakos": ["Machakos"],
    "Makueni": ["Wote", "Emali"],
    "Nyandarua": ["Ol Kalou", "Engineer"],
    "Nyeri": ["Nyeri"],
    "Kirinyaga": ["Kerugoya", "Kutus"],
    "Murang'a": ["Murang'a", "Kenol"],
    "Kiambu": ["Kiambu", "Thika", "Ruiru", "Limuru"],
    "Turkana": ["Lodwar"],
    "West Pokot": ["Kapenguria"],
    "Samburu": ["Maralal"],
    "Trans Nzoia": ["Kitale"],
    "Uasin Gishu": ["Eldoret"],
    "Elgeyo-Marakwet": ["Iten"],
    "Nandi": ["Kapsabet"],
    "Baringo": ["Kabarnet"],
    "Laikipia": ["Rumuruti", "Nanyuki"],
    "Nakuru": ["Nakuru", "Naivasha"],
    "Narok": ["Narok"],
    "Kajiado": ["Kajiado", "Ngong"],
    "Kericho": ["Kericho"],
    "Bomet": ["Bomet"],
    "Kakamega": ["Kakamega"],
    "Vihiga": ["Mbale"],
    "Bungoma": ["Bungoma"],
    "Busia": ["Busia"],
    "Siaya": ["Siaya"],
    "Kisumu": ["Kisumu"],
    "Homa Bay": ["Homa Bay"],
    "Migori": ["Migori"],
    "Kisii": ["Kisii"],
    "Nyamira": ["Nyamira"],
    "Nairobi": ["Nairobi"],
}


# =====================================================
# 3. DEFINE DATA GENERATION PARAMETERS
# =====================================================

NUM_CUSTOMERS = 10_000

START_DATE = date(2015, 1, 1)
END_DATE = date(2026, 11, 29)


# =====================================================
# 4. VALIDATE COUNTY CONFIGURATION
# =====================================================

if len(COUNTY_CITIES) != 47:
    raise ValueError(f"Expected 47 counties, found {len(COUNTY_CITIES)}")

print(f"Total Kenyan counties configured: {len(COUNTY_CITIES)}")


# =====================================================
# 5. CREATE FUNCTION TO GENERATE ONE CUSTOMER
# =====================================================


def generate_customer(customer_id):

    # Generate customer names
    first_name = fake.first_name()
    last_name = fake.last_name()

    # Generate unique synthetic email
    email = (
        f"{first_name.lower()}." f"{last_name.lower()}." f"{customer_id}@example.com"
    )

    # Generate gender category
    gender = random.choice(["Male", "Female", "Prefer not to say"])

    # Select county
    county = random.choice(list(COUNTY_CITIES.keys()))

    # Select a town belonging to that county
    city = random.choice(COUNTY_CITIES[county])

    # Generate registration date
    registration_date = fake.date_between_dates(
        date_start=START_DATE, date_end=END_DATE
    )

    # Generate customer age between approximately 18 and 85
    minimum_age_days = 18 * 365
    maximum_age_days = 85 * 365

    age_in_days = random.randint(minimum_age_days, maximum_age_days)

    # Calculate date of birth
    date_of_birth = registration_date - timedelta(days=age_in_days)

    # Generate synthetic Kenyan-style phone number
    phone = f"+2547{random.randint(0, 99999999):08d}"

    # Assign customer status
    customer_status = random.choices(["Active", "Inactive"], weights=[85, 15], k=1)[0]

    # Return customer record
    return {
        "customer_id": customer_id,
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "phone": phone,
        "gender": gender,
        "date_of_birth": date_of_birth,
        "registration_date": registration_date,
        "county": county,
        "city": city,
        "customer_status": customer_status,
    }


# =====================================================
# 6. GENERATE 10,000 CUSTOMERS
# =====================================================

customers = []

for customer_id in range(100001, 100001 + NUM_CUSTOMERS):

    customer = generate_customer(customer_id)

    customers.append(customer)


# =====================================================
# 7. CONVERT CUSTOMER RECORDS INTO DATAFRAME
# =====================================================

df = pd.DataFrame(customers)


# =====================================================
# 8. EXPORT DATASET TO CSV
# =====================================================

output_dir = Path("data/raw")

output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "customers.csv"

df.to_csv(output_file, index=False)


# =====================================================
# 9. DISPLAY DATA GENERATION SUMMARY
# =====================================================

print("\nCUSTOMER DATA GENERATION COMPLETED")

print(f"Total customers: {len(df)}")

print(f"Total columns: {len(df.columns)}")

print(f"Total counties: {df['county'].nunique()}")

print(f"Dataset location: {output_file}")


# =====================================================
# 10. DISPLAY SAMPLE RECORDS
# =====================================================

print("\nFIRST 5 CUSTOMERS")

print(df.head())


# =====================================================
# 11. DISPLAY CUSTOMER DISTRIBUTION BY COUNTY
# =====================================================

print("\nCUSTOMERS PER COUNTY")

print(df["county"].value_counts().sort_index())


# =====================================================
# 12. BASIC DATA VALIDATION
# =====================================================

print("\nDATA VALIDATION")

print("Duplicate customer IDs:", df["customer_id"].duplicated().sum())

print("Duplicate emails:", df["email"].duplicated().sum())

print("Missing values:", df.isnull().sum().sum())

print(
    "Invalid county-city combinations:",
    sum(
        city not in COUNTY_CITIES.get(county, [])
        for county, city in zip(df["county"], df["city"])
    ),
)

print("\nCUSTOMER GENERATION FINISHED SUCCESSFULLY!")
