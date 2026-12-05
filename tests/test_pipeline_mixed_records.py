from unittest.mock import MagicMock, patch

from src.etl.pipeline import run_pipeline


def test_pipeline_handles_mixed_valid_and_invalid_records():

    checkpoint = 9100021

    transactions = [
        {
            "transaction_id": checkpoint + 1,
            "account_id": 500001,
            "counterparty_account_id": None,
            "transaction_reference": "TEST-MIXED-VALID-001",
            "transaction_type": "Deposit",
            "amount": 5500.00,
            "currency": "KES",
            "transaction_date": "2026-12-04 10:30:00",
            "channel": "Mobile Banking",
            "transaction_status": "Successful",
        },
        {
            "transaction_id": checkpoint + 2,
            "account_id": 500001,
            "counterparty_account_id": None,
            "transaction_reference": "TEST-MIXED-INVALID-001",
            "transaction_type": "Crypto",
            "amount": 2500.00,
            "currency": "KES",
            "transaction_date": "2026-12-04 10:35:00",
            "channel": "ATM",
            "transaction_status": "Successful",
        },
    ]

    # Create a mock warehouse connection.
    mock_connection = MagicMock()

    # Configure the cursor context manager.
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value

    # Simulate the checkpoint returned by PostgreSQL.
    mock_cursor.fetchone.return_value = (checkpoint,)

    with (
        patch(
            "src.etl.pipeline.start_pipeline_log",
            return_value=999,
        ),
        patch(
            "src.etl.pipeline.get_checkpoint",
            return_value=checkpoint,
        ),
        patch(
            "src.etl.pipeline.extract_new_transactions",
            return_value=iter([transactions]),
        ),
        patch(
            "src.etl.pipeline.get_warehouse_connection",
            return_value=mock_connection,
        ),
        patch(
            "src.etl.pipeline.save_rejected_transactions_in_transaction",
            return_value=1,
        ),
        patch(
            "src.etl.pipeline.load_transactions_in_transaction",
            return_value=1,
        ),
        patch(
            "src.etl.pipeline.update_checkpoint_in_transaction",
        ) as update_checkpoint,
        patch(
            "src.etl.pipeline.finish_pipeline_log",
        ) as finish_log,
    ):

        result = run_pipeline(batch_size=10000)

    # Verify pipeline results.
    assert result["status"] == "success"
    assert result["extracted"] == 2
    assert result["loaded"] == 1
    assert result["rejected"] == 1
    assert result["checkpoint"] == checkpoint + 2

    # Verify checkpoint advancement was requested.
    update_checkpoint.assert_called_once()

    # Verify successful pipeline logging.
    finish_log.assert_called_once()

    # Verify the warehouse transaction was committed.
    mock_connection.commit.assert_called_once()

    print("Mixed-record pipeline test passed.")
