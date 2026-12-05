import pytest
from unittest.mock import patch

from src.etl.pipeline import run_pipeline


conflicting_transaction = {
    "transaction_id": 9100013,
    "account_id": 500001,
    "counterparty_account_id": None,
    "transaction_reference": "ETL-INTEGRATION-MIXED-VALID-001",
    "transaction_type": "Deposit",
    "amount": 6000.00,
    "currency": "KES",
    "transaction_date": "2026-12-04 13:00:00",
    "channel": "Mobile Banking",
    "transaction_status": "Successful",
}


def mocked_extraction(last_transaction_id, batch_size):
    yield [conflicting_transaction]


def test_pipeline_rejects_conflicting_duplicate_transaction():

    with patch(
        "src.etl.pipeline.extract_new_transactions",
        side_effect=mocked_extraction,
    ):

        with pytest.raises(ValueError):
            run_pipeline(batch_size=100)
