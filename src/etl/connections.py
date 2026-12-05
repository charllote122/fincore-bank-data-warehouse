import psycopg

from src.etl.config import (
    DB_HOST,
    DB_PORT,
    DB_USER,
    DB_PASSWORD,
    SOURCE_DB_NAME,
    WAREHOUSE_DB_NAME,
)


def get_source_connection():
    """
    Connect to the FinCore Bank source database.
    """
    connection = psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=SOURCE_DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )

    return connection


def get_warehouse_connection():
    """
    Connect to the FinCore Bank data warehouse.
    """
    connection = psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=WAREHOUSE_DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )

    return connection
