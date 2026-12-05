from datetime import datetime
from decimal import Decimal, InvalidOperation


REQUIRED_FIELDS = [
    "transaction_id",
    "transaction_reference",
    "account_id",
    "transaction_date",
    "amount",
    "currency",
    "channel",
    "transaction_type",
    "transaction_status",
]


TEXT_FIELDS = [
    "transaction_reference",
    "currency",
    "channel",
    "transaction_type",
    "transaction_status",
]


def transform_transaction(transaction):
    """
    Clean and standardize one transaction record.

    The returned dictionary preserves the fields expected
    by the warehouse loader.
    """

    if not isinstance(transaction, dict):
        raise TypeError("Transaction must be a dictionary.")

    missing_fields = [
        field for field in REQUIRED_FIELDS
        if field not in transaction or transaction[field] is None
    ]

    if missing_fields:
        raise ValueError(
            f"Missing required transaction fields: {missing_fields}"
        )

    transformed = transaction.copy()

    # 1. Normalize text fields.
    for field in TEXT_FIELDS:
        value = transformed[field]

        if not isinstance(value, str):
            raise TypeError(f"{field} must be a string.")

        transformed[field] = value.strip()

        if not transformed[field]:
            raise ValueError(f"{field} cannot be empty.")

    # 2. Convert transaction and account IDs.
    for field in ("transaction_id", "account_id"):
        try:
            value = transformed[field]

            if isinstance(value, bool):
                raise ValueError

            converted = int(value)

            if str(value).strip() != str(converted):
                raise ValueError

            transformed[field] = converted

        except (ValueError, TypeError):
            raise ValueError(f"{field} must be a valid integer.")

    # 3. Convert optional counterparty account ID.
    counterparty_id = transformed.get("counterparty_account_id")

    if counterparty_id is not None:
        try:
            if isinstance(counterparty_id, bool):
                raise ValueError

            converted = int(counterparty_id)

            if str(counterparty_id).strip() != str(converted):
                raise ValueError

            transformed["counterparty_account_id"] = converted

        except (ValueError, TypeError):
            raise ValueError(
                "counterparty_account_id must be a valid integer or None."
            )

    # 4. Convert amount to Decimal.
    try:
        amount = Decimal(str(transformed["amount"]))

        if not amount.is_finite():
            raise InvalidOperation

        transformed["amount"] = amount

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Transaction amount must be a valid finite number.")

    # 5. Convert transaction date to datetime.
    try:
        date_value = transformed["transaction_date"]

        if isinstance(date_value, datetime):
            transformed["transaction_date"] = date_value
        else:
            transformed["transaction_date"] = datetime.fromisoformat(
                str(date_value)
            )

    except (ValueError, TypeError):
        raise ValueError(
            "transaction_date must be a valid ISO date or timestamp."
        )

    return transformed


def transform_transactions(transactions):
    """
    Transform a batch of transaction records.
    """

    if not isinstance(transactions, list):
        raise TypeError("Transactions must be provided as a list.")

    return [
        transform_transaction(transaction)
        for transaction in transactions
    ]
