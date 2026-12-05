import pytest

from src.etl.connections import (
    get_source_connection,
    get_warehouse_connection,
)


@pytest.mark.parametrize(
    "connection_function, expected_database",
    [
        (get_source_connection, "fincore_bank"),
        (get_warehouse_connection, "fincore_warehouse"),
    ],
)
def test_database_connection(connection_function, expected_database):

    connection = None

    try:
        connection = connection_function()

        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database();")
            result = cursor.fetchone()

        assert result is not None
        assert result[0] == expected_database

    finally:
        if connection is not None:
            connection.close()
