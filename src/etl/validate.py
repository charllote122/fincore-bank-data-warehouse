from decimal import Decimal

# Accepted transaction values from our source database.
VALID_TRANSACTION_TYPES = {
    "Deposit",
    "Withdrawal",
    "Transfer",
}

VALID_TRANSACTION_STATUSES = {
    "Successful",
    "Failed",
    "Pending",
}

VALID_CHANNELS = {
    "ATM",
    "Agent",
    "Branch",
    "Internet Banking",
    "Mobile Banking",
}


# Fields that every transaction must contain.
REQUIRED_FIELDS = [
    "transaction_id",
    "account_id",
    "transaction_reference",
    "transaction_type",
    "amount",
    "currency",
    "transaction_date",
    "channel",
    "transaction_status",
]


def validate_transaction(transaction):
    """
    Validate one transaction.

    Returns:
        (True, []) when valid.
        (False, errors) when invalid.
    """

    errors = []

    # 1. Check required fields.
    for field in REQUIRED_FIELDS:
        if transaction.get(field) is None:
            errors.append(f"Missing required field: {field}")

    # Stop further checks if essential fields are missing.
    if errors:
        return False, errors

    # 2. Check transaction ID.
    if not isinstance(transaction["transaction_id"], int):
        errors.append("Transaction ID must be an integer.")

    # 3. Check account ID.
    if not isinstance(transaction["account_id"], int):
        errors.append("Account ID must be an integer.")

    # 4. Check transaction reference.
    if not str(transaction["transaction_reference"]).strip():
        errors.append("Transaction reference cannot be empty.")

    # 5. Check transaction type.
    if transaction["transaction_type"] not in VALID_TRANSACTION_TYPES:
        errors.append(f"Invalid transaction type: {transaction['transaction_type']}")

    # 6. Check transaction status.
    if transaction["transaction_status"] not in VALID_TRANSACTION_STATUSES:
        errors.append(
            f"Invalid transaction status: {transaction['transaction_status']}"
        )

    # 7. Check transaction channel.
    if transaction["channel"] not in VALID_CHANNELS:
        errors.append(f"Invalid transaction channel: {transaction['channel']}")

    # 8. Check transaction amount.
    try:
        amount = Decimal(str(transaction["amount"]))

        if not amount.is_finite():
            errors.append("Transaction amount must be finite.")
        elif amount <= 0:
            errors.append("Transaction amount must be greater than zero.")

    except Exception:
        errors.append("Transaction amount must be a valid number.")

    # 9. Check currency.
    if transaction["currency"] != "KES":
        errors.append("Unsupported transaction currency.")

    # 10. Check transaction date.
    if not transaction["transaction_date"]:
        errors.append("Transaction date cannot be empty.")

    return len(errors) == 0, errors


def validate_transactions(transactions):
    """
    Validate a batch of transactions.

    Returns:
        valid_transactions
        rejected_transactions
    """

    valid_transactions = []
    rejected_transactions = []

    seen_transaction_ids = set()
    seen_references = set()

    for transaction in transactions:

        is_valid, errors = validate_transaction(transaction)

        transaction_id = transaction.get("transaction_id")
        reference = transaction.get("transaction_reference")

        # Detect duplicate transaction IDs within the batch.
        if transaction_id in seen_transaction_ids:
            errors.append("Duplicate transaction ID in batch.")

        # Detect duplicate transaction references within the batch.
        if reference in seen_references:
            errors.append("Duplicate transaction reference in batch.")

        if transaction_id is not None:
            seen_transaction_ids.add(transaction_id)

        if reference is not None:
            seen_references.add(reference)

        if errors:
            rejected_transactions.append(
                {
                    "transaction": transaction,
                    "errors": errors,
                }
            )
        else:
            valid_transactions.append(transaction)

    return valid_transactions, rejected_transactions


def get_validation_summary(valid_transactions, rejected_transactions):
    """
    Generate a summary of validation results.
    """

    total = len(valid_transactions) + len(rejected_transactions)

    return {
        "total_records": total,
        "valid_records": len(valid_transactions),
        "rejected_records": len(rejected_transactions),
        "success_rate": (
            round((len(valid_transactions) / total) * 100, 2) if total else 0
        ),
    }
