from src.etl.connections import get_warehouse_connection
from src.etl.extract import get_checkpoint, update_checkpoint_in_transaction
from src.etl.validate import validate_transactions
from src.etl.reject import save_rejected_transactions_in_transaction
from src.etl.load import load_transactions_in_transaction


def test_partial_failure_recovery():

    print("\nPARTIAL FAILURE RECOVERY TEST")

    # Read the current checkpoint.
    checkpoint_before = get_checkpoint()

    # Generate IDs above the current checkpoint.
    valid_id = checkpoint_before + 1
    invalid_id = checkpoint_before + 2

    transactions = [
        {
            "transaction_id": valid_id,
            "account_id": 500001,
            "counterparty_account_id": None,
            "transaction_reference": f"ETL-PARTIAL-VALID-{valid_id}",
            "transaction_type": "Deposit",
            "amount": 3000.00,
            "currency": "KES",
            "transaction_date": "2026-12-04 12:20:00",
            "channel": "Mobile Banking",
            "transaction_status": "Successful",
        },
        {
            "transaction_id": invalid_id,
            "account_id": 500001,
            "counterparty_account_id": None,
            "transaction_reference": f"ETL-PARTIAL-INVALID-{invalid_id}",
            "transaction_type": "Crypto",
            "amount": 1500.00,
            "currency": "KES",
            "transaction_date": "2026-12-04 12:25:00",
            "channel": "ATM",
            "transaction_status": "Successful",
        },
    ]

    connection = None

    try:
        # Validate records.
        valid_records, rejected_records = validate_transactions(transactions)

        assert len(valid_records) == 1
        assert len(rejected_records) == 1

        connection = get_warehouse_connection()

        # Lock the checkpoint row.
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT last_processed_id
                FROM warehouse.etl_checkpoint
                WHERE pipeline_name = %s
                FOR UPDATE;
                """,
                ("bank_transactions_pipeline",),
            )

            locked_checkpoint = cursor.fetchone()

            assert locked_checkpoint is not None
            assert locked_checkpoint[0] == checkpoint_before

        # Save rejected records.
        saved_count = save_rejected_transactions_in_transaction(
            connection,
            rejected_records,
        )

        # Load valid records.
        loaded_count = load_transactions_in_transaction(
            connection,
            valid_records,
        )

        # Advance checkpoint to the highest extracted ID.
        update_checkpoint_in_transaction(
            connection,
            invalid_id,
        )

        assert saved_count == 1
        assert loaded_count == 1

        print(f"Valid records: {len(valid_records)}")
        print(f"Rejected records: {len(rejected_records)}")
        print(f"Loaded records: {loaded_count}")
        print(f"Rejected records saved: {saved_count}")

    finally:
        if connection is not None:
            # Roll back all test changes, including the checkpoint.
            connection.rollback()
            connection.close()

    # Verify the checkpoint was not permanently changed.
    checkpoint_after = get_checkpoint()

    assert checkpoint_after == checkpoint_before

    print("Checkpoint restored successfully.")
