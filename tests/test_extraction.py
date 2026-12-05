from unittest.mock import MagicMock, patch

import pytest

from src.etl.extract import (
    get_checkpoint,
    update_checkpoint,
    update_checkpoint_in_transaction,
    get_last_loaded_transaction_id,
    extract_transactions,
    extract_transactions_in_batches,
    extract_new_transactions,
)


COLUMNS = [
    "transaction_id",
    "account_id",
    "counterparty_account_id",
    "transaction_reference",
    "transaction_type",
    "amount",
    "currency",
    "transaction_date",
    "channel",
    "transaction_status",
]

ROW_1 = (
    9200001, 500001, None, "TEST-001", "Deposit",
    2500, "KES", None, "Mobile Banking", "Successful"
)

ROW_2 = (
    9200002, 500001, None, "TEST-002", "Withdrawal",
    1000, "KES", None, "ATM", "Successful"
)

ROW_3 = (
    9200003, 500001, None, "TEST-003", "Transfer",
    500, "KES", None, "Branch", "Pending"
)


def configure_cursor(cursor, rows):
    cursor.description = [
        type("Column", (), {"name": column})()
        for column in COLUMNS
    ]
    cursor.fetchall.return_value = rows


@patch("src.etl.extract.get_warehouse_connection")
def test_get_checkpoint_returns_saved_checkpoint(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = (9100021,)

    assert get_checkpoint() == 9100021
    connection.close.assert_called_once()


@patch("src.etl.extract.get_warehouse_connection")
def test_get_checkpoint_raises_when_checkpoint_is_missing(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = None

    with pytest.raises(ValueError, match="No checkpoint found"):
        get_checkpoint()

    connection.close.assert_called_once()


@patch("src.etl.extract.get_warehouse_connection")
def test_update_checkpoint_commits_and_closes_connection(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.rowcount = 1

    update_checkpoint(9200001)

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


@patch("src.etl.extract.get_warehouse_connection")
def test_update_checkpoint_rolls_back_when_no_row_is_updated(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.rowcount = 0

    with pytest.raises(ValueError, match="Checkpoint was not updated"):
        update_checkpoint(9200001)

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


def test_update_checkpoint_in_transaction_does_not_commit():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.rowcount = 1

    update_checkpoint_in_transaction(connection, 9200001)

    connection.commit.assert_not_called()
    connection.rollback.assert_not_called()


def test_update_checkpoint_in_transaction_raises_if_update_fails():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.rowcount = 0

    with pytest.raises(ValueError, match="Checkpoint update failed"):
        update_checkpoint_in_transaction(connection, 9200001)

    connection.commit.assert_not_called()


@patch("src.etl.extract.get_warehouse_connection")
def test_get_last_loaded_transaction_id_returns_maximum(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = (9200003,)

    assert get_last_loaded_transaction_id() == 9200003
    connection.close.assert_called_once()


@patch("src.etl.extract.get_warehouse_connection")
def test_get_last_loaded_transaction_id_returns_zero_for_empty_table(
    mock_connection,
):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = (0,)

    assert get_last_loaded_transaction_id() == 0


@patch("src.etl.extract.get_source_connection")
def test_extract_transactions_returns_dictionary_records(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    configure_cursor(cursor, [ROW_1, ROW_2])

    result = extract_transactions(limit=2)

    assert len(result) == 2
    assert result[0]["transaction_id"] == 9200001
    assert result[1]["transaction_id"] == 9200002
    connection.close.assert_called_once()


@patch("src.etl.extract.get_source_connection")
def test_extract_transactions_returns_empty_list(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    configure_cursor(cursor, [])

    assert extract_transactions() == []


@patch("src.etl.extract.get_source_connection")
def test_extract_transactions_in_batches_splits_records(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    cursor.description = [
        type("Column", (), {"name": column})()
        for column in COLUMNS
    ]
    cursor.fetchmany.side_effect = [[ROW_1, ROW_2], [ROW_3], []]

    batches = list(extract_transactions_in_batches(batch_size=2))

    assert len(batches) == 2
    assert len(batches[0]) == 2
    assert len(batches[1]) == 1
    assert batches[0][0]["transaction_id"] == 9200001
    assert batches[1][0]["transaction_id"] == 9200003
    connection.close.assert_called_once()


@patch("src.etl.extract.get_source_connection")
def test_incremental_extraction_returns_only_new_records(mock_connection):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    cursor.description = [
        type("Column", (), {"name": column})()
        for column in COLUMNS
    ]
    cursor.fetchmany.side_effect = [[ROW_2, ROW_3], []]

    batches = list(
        extract_new_transactions(
            last_transaction_id=9200001,
            batch_size=2,
        )
    )

    extracted = [item for batch in batches for item in batch]

    assert len(extracted) == 2
    assert [item["transaction_id"] for item in extracted] == [
        9200002, 9200003
    ]
    assert all(item["transaction_id"] > 9200001 for item in extracted)
    connection.close.assert_called_once()


@patch("src.etl.extract.get_source_connection")
def test_incremental_extraction_returns_empty_when_no_new_records(
    mock_connection,
):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    cursor.description = [
        type("Column", (), {"name": column})()
        for column in COLUMNS
    ]
    cursor.fetchmany.return_value = []

    result = list(
        extract_new_transactions(
            last_transaction_id=9200003,
            batch_size=2,
        )
    )

    assert result == []
    connection.close.assert_called_once()


@patch("src.etl.extract.get_source_connection")
def test_incremental_extraction_preserves_transaction_fields(
    mock_connection,
):
    connection = mock_connection.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    cursor.description = [
        type("Column", (), {"name": column})()
        for column in COLUMNS
    ]
    cursor.fetchmany.side_effect = [[ROW_1], []]

    batches = list(
        extract_new_transactions(
            last_transaction_id=9200000,
            batch_size=1,
        )
    )

    transaction = batches[0][0]

    assert set(transaction.keys()) == set(COLUMNS)
    assert transaction["account_id"] == 500001
    assert transaction["transaction_reference"] == "TEST-001"
    assert transaction["currency"] == "KES"
