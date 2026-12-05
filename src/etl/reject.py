import json

from src.etl.connections import get_warehouse_connection


def save_rejected_transactions_in_transaction(
    connection,
    rejected_transactions,
):
    """
    Save rejected transactions using a shared connection.

    Does NOT commit, rollback, or close the connection.
    """

    if not rejected_transactions:
        print("No rejected transactions to save.")
        return 0

    with connection.cursor() as cursor:

        for rejected in rejected_transactions:

            transaction = rejected["transaction"]
            errors = rejected["errors"]

            rejection_reason = "; ".join(errors)

            raw_record = json.dumps(
                transaction,
                default=str,
            )

            cursor.execute(
                """
                INSERT INTO staging.rejected_transactions (
                    transaction_id,
                    transaction_reference,
                    rejection_reason,
                    raw_record,
                    pipeline_name
                )
                VALUES (%s, %s, %s, %s::jsonb, %s);
                """,
                (
                    transaction.get("transaction_id"),
                    transaction.get("transaction_reference"),
                    rejection_reason,
                    raw_record,
                    "bank_transactions_pipeline",
                ),
            )

    saved_count = len(rejected_transactions)

    print(f"Saved rejected transactions: {saved_count}")

    return saved_count


def save_rejected_transactions(rejected_transactions):
    """
    Standalone rejection saver with its own transaction.
    """

    if not rejected_transactions:
        print("No rejected transactions to save.")
        return 0

    connection = None

    try:
        connection = get_warehouse_connection()

        saved_count = save_rejected_transactions_in_transaction(
            connection,
            rejected_transactions,
        )

        connection.commit()

        return saved_count

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print(f"Saving rejected transactions failed: {error}")
        raise

    finally:

        if connection is not None:
            connection.close()
