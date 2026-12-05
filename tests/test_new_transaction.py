import pytest

from src.etl.connections import get_warehouse_connection
from src.etl.extract import get_checkpoint
from src.etl.load import load_transactions_in_transaction


def test_new_transaction_is_accepted_and_rolled_back():

    # Get the current checkpoint.
    current_checkpoint = get_checkpoint()

    # Use a transaction ID above the current checkpoint.
    test_transaction_id = current_checkpoint + 1

    new_transaction = {
        "transaction_id": test_transaction_id,
        "account_id": 500001,
        "counterparty_account_id": None,
        "transaction_reference": (f"ETL-IDEMPOTENCY-TEST-{test_transaction_id}"),
        "transaction_type": "Deposit",
        "amount": 2500.00,
        "currency": "KES",
        "transaction_date": "2026-12-04 10:30:00",
        "channel": "Mobile Banking",
        "transaction_status": "Successful",
    }

    connection = None

    try:
        connection = get_warehouse_connection()

        # Attempt to load the new transaction.
        loaded = load_transactions_in_transaction(
            connection,
            [new_transaction],
        )

        # Verify that exactly one transaction was loaded.
        assert loaded == 1

    finally:
        if connection is not None:
            # Undo the test insertion.
            connection.rollback()
            connection.close()
