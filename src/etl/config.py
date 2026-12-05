import os
from dotenv import load_dotenv

# Load environment variables from the project root .env file
load_dotenv()


# Shared PostgreSQL settings
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Database names
SOURCE_DB_NAME = os.getenv("SOURCE_DB_NAME", "fincore_bank")
WAREHOUSE_DB_NAME = os.getenv("WAREHOUSE_DB_NAME", "fincore_warehouse")


# Check that required credentials exist
required_settings = {
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
}

missing_settings = [name for name, value in required_settings.items() if not value]

if missing_settings:
    raise ValueError(
        f"Missing required environment variables: {', '.join(missing_settings)}"
    )
