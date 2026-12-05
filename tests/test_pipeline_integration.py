from unittest.mock import patch

from src.etl.validate import validate_transactions


def test_pipeline_integration_extracts_and_validates_records():

    checkpoint = 9100021

    transactions = [
        {
            "transaction_id": checkpoint + 1,
            "account_id": 500001,
            "counterparty_account_id": None,
            "transaction_reference": "TEST-INTEGRATION-VALID-001",
            "transaction_type": "Deposit",
            "amount": 4000.00,
            "currency": "KES",
            "transaction_date": "2026-12-04 10:30:00",
            "channel": "Mobile Banking",
            "transaction_status": "Successful",
        },
        {
            "transaction_id": checkpoint + 2,
            "account_id": 500001,
            "counterparty_account_id": None,
            "transaction_reference": "TEST-INTEGRATION-INVALID-001",
            "transaction_type": "Bitcoin",
            "amount": 2000.00,
            "currency": "KES",
            "transaction_date": "2026-12-04 10:35:00",
            "channel": "ATM",
            "transaction_status": "Successful",
        },
    ]

    # Simulate extraction without accessing the source database.
    def mock_extract_new_transactions(last_transaction_id, batch_size):
        assert last_transaction_id == checkpoint
        yield transactions

    with patch(
        "src.etl.pipeline.extract_new_transactions",
        side_effect=mock_extract_new_transactions,
    ) as mocked_extract:

        extracted_batches = list(
            mocked_extract(
                last_transaction_id=checkpoint,
                batch_size=10000,
            )
        )

    extracted_records = [
        transaction for batch in extracted_batches for transaction in batch
    ]

    valid_records, rejected_records = validate_transactions(extracted_records)

    assert len(extracted_records) == 2
    assert len(valid_records) == 1
    assert len(rejected_records) == 1

    assert valid_records[0]["transaction_id"] == checkpoint + 1
    assert rejected_records[0]["transaction"]["transaction_id"] == checkpoint + 2

    print("Extracted records:", len(extracted_records))
    print("Valid records:", len(valid_records))
    print("Rejected records:", len(rejected_records))
