from unittest.mock import patch

from src.etl.pipeline import run_pipeline


duplicate_transaction = {
    "transaction_id": 9100013,
    "account_id": 500001,
    "counterparty_account_id": None,
    "transaction_reference": "ETL-INTEGRATION-MIXED-VALID-001",
    "transaction_type": "Deposit",
    "amount": 5500.00,
    "currency": "KES",
    "transaction_date": "2026-12-04 13:00:00",
    "channel": "Mobile Banking",
    "transaction_status": "Successful",
}


def mocked_extraction(last_transaction_id, batch_size):
    print("Mock extraction activated.")
    print(f"Starting checkpoint: {last_transaction_id}")

    yield [duplicate_transaction]


def test_pipeline_skips_existing_duplicate_transaction():

    with patch(
        "src.etl.pipeline.extract_new_transactions",
        side_effect=mocked_extraction,
    ):
        result = run_pipeline(batch_size=100)

    assert result["status"] == "success"
    assert result["loaded"] == 0
    assert result["checkpoint"] >= duplicate_transaction["transaction_id"]
