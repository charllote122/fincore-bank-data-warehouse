from datetime import datetime
from decimal import Decimal

import pytest

from src.etl.validate import (
    validate_transaction,
    validate_transactions,
    get_validation_summary,
)


@pytest.fixture
def valid_transaction():
    return {
        "transaction_id": 9200001,
        "account_id": 500001,
        "counterparty_account_id": None,
        "transaction_reference": "TEST-VALID-001",
        "transaction_type": "Deposit",
        "amount": Decimal("2500.00"),
        "currency": "KES",
        "transaction_date": datetime(2026, 12, 5, 10, 30),
        "channel": "Mobile Banking",
        "transaction_status": "Successful",
    }


def test_valid_transaction_is_accepted(valid_transaction):
    is_valid, errors = validate_transaction(valid_transaction)

    assert is_valid is True
    assert errors == []


@pytest.mark.parametrize(
    ("field", "value", "expected_error"),
    [
        ("transaction_type", "Crypto", "Invalid transaction type: Crypto"),
        ("transaction_status", "Unknown", "Invalid transaction status: Unknown"),
        ("channel", "Social Media", "Invalid transaction channel: Social Media"),
        ("currency", "USD", "Unsupported transaction currency."),
        ("amount", Decimal("0"), "Transaction amount must be greater than zero."),
        ("amount", Decimal("-50"), "Transaction amount must be greater than zero."),
        ("amount", Decimal("NaN"), "Transaction amount must be finite."),
        ("transaction_reference", "   ", "Transaction reference cannot be empty."),
        ("transaction_date", None, "Missing required field: transaction_date"),
    ],
)
def test_invalid_transaction_values_are_rejected(
    valid_transaction,
    field,
    value,
    expected_error,
):
    valid_transaction[field] = value

    is_valid, errors = validate_transaction(valid_transaction)

    assert is_valid is False
    assert expected_error in errors


def test_missing_required_field_is_rejected(valid_transaction):
    del valid_transaction["account_id"]

    is_valid, errors = validate_transaction(valid_transaction)

    assert is_valid is False
    assert "Missing required field: account_id" in errors


@pytest.mark.parametrize(
    ("field", "value", "expected_error"),
    [
        ("transaction_id", "9200001", "Transaction ID must be an integer."),
        ("account_id", "500001", "Account ID must be an integer."),
    ],
)
def test_identifier_fields_must_be_integers(
    valid_transaction,
    field,
    value,
    expected_error,
):
    valid_transaction[field] = value

    is_valid, errors = validate_transaction(valid_transaction)

    assert is_valid is False
    assert expected_error in errors


def test_invalid_amount_text_is_rejected(valid_transaction):
    valid_transaction["amount"] = "not-a-number"

    is_valid, errors = validate_transaction(valid_transaction)

    assert is_valid is False
    assert "Transaction amount must be a valid number." in errors


def test_batch_validation_separates_valid_and_rejected_records(
    valid_transaction,
):
    invalid_transaction = valid_transaction.copy()
    invalid_transaction["transaction_id"] = 9200002
    invalid_transaction["transaction_reference"] = "TEST-INVALID-001"
    invalid_transaction["transaction_type"] = "Crypto"

    valid_records, rejected_records = validate_transactions(
        [valid_transaction, invalid_transaction]
    )

    assert len(valid_records) == 1
    assert len(rejected_records) == 1
    assert valid_records[0]["transaction_id"] == 9200001
    assert rejected_records[0]["transaction"]["transaction_id"] == 9200002
    assert "Invalid transaction type: Crypto" in rejected_records[0]["errors"]


def test_duplicate_transaction_id_in_batch_is_rejected(valid_transaction):
    duplicate = valid_transaction.copy()
    duplicate["transaction_reference"] = "TEST-VALID-002"

    valid_records, rejected_records = validate_transactions(
        [valid_transaction, duplicate]
    )

    assert len(valid_records) == 1
    assert len(rejected_records) == 1
    assert "Duplicate transaction ID in batch." in rejected_records[0]["errors"]


def test_duplicate_reference_in_batch_is_rejected(valid_transaction):
    duplicate = valid_transaction.copy()
    duplicate["transaction_id"] = 9200002

    valid_records, rejected_records = validate_transactions(
        [valid_transaction, duplicate]
    )

    assert len(valid_records) == 1
    assert len(rejected_records) == 1
    assert (
        "Duplicate transaction reference in batch."
        in rejected_records[0]["errors"]
    )


def test_validation_summary_calculates_correct_counts(valid_transaction):
    invalid_transaction = valid_transaction.copy()
    invalid_transaction["transaction_id"] = 9200002
    invalid_transaction["transaction_reference"] = "TEST-INVALID-002"
    invalid_transaction["transaction_status"] = "Unknown"

    valid_records, rejected_records = validate_transactions(
        [valid_transaction, invalid_transaction]
    )

    summary = get_validation_summary(valid_records, rejected_records)

    assert summary == {
        "total_records": 2,
        "valid_records": 1,
        "rejected_records": 1,
        "success_rate": 50.0,
    }


def test_empty_batch_returns_zero_summary():
    valid_records, rejected_records = validate_transactions([])

    summary = get_validation_summary(valid_records, rejected_records)

    assert valid_records == []
    assert rejected_records == []
    assert summary == {
        "total_records": 0,
        "valid_records": 0,
        "rejected_records": 0,
        "success_rate": 0,
    }
