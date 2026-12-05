from datetime import datetime
from decimal import Decimal

import pytest

from src.etl.transform import (
    transform_transaction,
    transform_transactions,
)


@pytest.fixture
def valid_transaction():
    return {
        "transaction_id": "9100100",
        "transaction_reference": " TXN-9100100 ",
        "account_id": "500001",
        "counterparty_account_id": None,
        "transaction_date": "2026-12-05T09:30:00",
        "amount": "1250.75",
        "currency": " KES ",
        "channel": " Mobile Banking ",
        "transaction_type": " Transfer ",
        "transaction_status": " Successful ",
    }


def test_transform_converts_ids_to_integers(valid_transaction):
    result = transform_transaction(valid_transaction)

    assert result["transaction_id"] == 9100100
    assert result["account_id"] == 500001


def test_transform_trims_text_fields(valid_transaction):
    result = transform_transaction(valid_transaction)

    assert result["transaction_reference"] == "TXN-9100100"
    assert result["currency"] == "KES"
    assert result["channel"] == "Mobile Banking"
    assert result["transaction_type"] == "Transfer"
    assert result["transaction_status"] == "Successful"


def test_transform_converts_amount_to_decimal(valid_transaction):
    result = transform_transaction(valid_transaction)

    assert result["amount"] == Decimal("1250.75")
    assert isinstance(result["amount"], Decimal)


def test_transform_preserves_decimal_precision(valid_transaction):
    valid_transaction["amount"] = "123456789.123456"

    result = transform_transaction(valid_transaction)

    assert result["amount"] == Decimal("123456789.123456")


def test_transform_converts_date_to_datetime(valid_transaction):
    result = transform_transaction(valid_transaction)

    assert result["transaction_date"] == datetime(2026, 12, 5, 9, 30)
    assert isinstance(result["transaction_date"], datetime)


def test_transform_preserves_optional_counterparty(valid_transaction):
    result = transform_transaction(valid_transaction)

    assert result["counterparty_account_id"] is None


def test_transform_converts_counterparty_id(valid_transaction):
    valid_transaction["counterparty_account_id"] = "500002"

    result = transform_transaction(valid_transaction)

    assert result["counterparty_account_id"] == 500002


def test_transform_does_not_modify_original_record(valid_transaction):
    original = valid_transaction.copy()

    transform_transaction(valid_transaction)

    assert valid_transaction == original


def test_transform_rejects_non_dictionary():
    with pytest.raises(TypeError):
        transform_transaction("not a dictionary")


def test_transform_rejects_missing_required_field(valid_transaction):
    del valid_transaction["amount"]

    with pytest.raises(ValueError, match="Missing required"):
        transform_transaction(valid_transaction)


def test_transform_rejects_invalid_amount(valid_transaction):
    valid_transaction["amount"] = "not-a-number"

    with pytest.raises(ValueError, match="amount"):
        transform_transaction(valid_transaction)


def test_transform_rejects_infinite_amount(valid_transaction):
    valid_transaction["amount"] = "Infinity"

    with pytest.raises(ValueError, match="amount"):
        transform_transaction(valid_transaction)


def test_transform_rejects_invalid_transaction_date(valid_transaction):
    valid_transaction["transaction_date"] = "not-a-date"

    with pytest.raises(ValueError, match="transaction_date"):
        transform_transaction(valid_transaction)


def test_transform_rejects_invalid_transaction_id(valid_transaction):
    valid_transaction["transaction_id"] = "9100100.5"

    with pytest.raises(ValueError, match="transaction_id"):
        transform_transaction(valid_transaction)


def test_transform_rejects_empty_text_field(valid_transaction):
    valid_transaction["channel"] = "   "

    with pytest.raises(ValueError, match="channel"):
        transform_transaction(valid_transaction)


def test_transform_batch_returns_transformed_records(valid_transaction):
    second = valid_transaction.copy()
    second["transaction_id"] = "9100101"
    second["transaction_reference"] = "TXN-9100101"

    results = transform_transactions([valid_transaction, second])

    assert len(results) == 2
    assert results[0]["transaction_id"] == 9100100
    assert results[1]["transaction_id"] == 9100101
    assert all(isinstance(row["amount"], Decimal) for row in results)


def test_transform_batch_rejects_non_list():
    with pytest.raises(TypeError, match="list"):
        transform_transactions("not a list")


def test_transform_batch_accepts_empty_list():
    assert transform_transactions([]) == []
