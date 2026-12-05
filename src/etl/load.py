from decimal import Decimal
from datetime import datetime

from src.etl.connections import get_warehouse_connection
from src.etl.extract import update_checkpoint_in_transaction

PIPELINE_NAME = "bank_transactions_pipeline"


def normalize_timestamp(value):
    """
    Convert timestamps into comparable Python datetime objects.
    """

    if isinstance(value, datetime):
        return value

    return datetime.fromisoformat(str(value))


def identify_existing_transactions(cursor, transactions):
    """
    Find existing warehouse transactions by ID or reference.

    Returns two dictionaries:
        existing_by_id
        existing_by_reference
    """

    transaction_ids = [transaction["transaction_id"] for transaction in transactions]

    references = [transaction["transaction_reference"] for transaction in transactions]

    cursor.execute(
        """
        SELECT
            ft.transaction_id,
            ft.transaction_reference,
            da.account_id,
            ft.counterparty_account_id,
            ft.transaction_timestamp,
            ft.amount,
            ft.currency,
            ch.channel_name,
            tt.transaction_type,
            ts.transaction_status

        FROM warehouse.fact_transactions ft

        JOIN warehouse.dim_account da
            ON ft.account_key = da.account_key

        JOIN warehouse.dim_channel ch
            ON ft.channel_key = ch.channel_key

        JOIN warehouse.dim_transaction_type tt
            ON ft.transaction_type_key = tt.transaction_type_key

        JOIN warehouse.dim_transaction_status ts
            ON ft.transaction_status_key = ts.transaction_status_key

        WHERE ft.transaction_id = ANY(%s)
           OR ft.transaction_reference = ANY(%s);
        """,
        (transaction_ids, references),
    )

    existing_records = cursor.fetchall()

    existing_by_id = {row[0]: row for row in existing_records}

    existing_by_reference = {row[1]: row for row in existing_records}

    return existing_by_id, existing_by_reference


def is_exact_duplicate(transaction, existing_record):
    """
    Determine whether an incoming transaction matches
    an existing warehouse transaction exactly.
    """

    return (
        transaction["transaction_id"] == existing_record[0]
        and transaction["transaction_reference"] == existing_record[1]
        and transaction["account_id"] == existing_record[2]
        and transaction.get("counterparty_account_id") == existing_record[3]
        and normalize_timestamp(transaction["transaction_date"]) == existing_record[4]
        and Decimal(str(transaction["amount"])) == existing_record[5]
        and transaction["currency"] == existing_record[6]
        and transaction["channel"] == existing_record[7]
        and transaction["transaction_type"] == existing_record[8]
        and transaction["transaction_status"] == existing_record[9]
    )


def load_transactions_in_transaction(connection, transactions):
    """
    Insert valid transactions into the warehouse.

    Exact duplicates are skipped.
    Conflicting duplicates raise errors.

    Uses a connection supplied by the caller.
    Does NOT commit, rollback, or close the connection.
    """

    if not transactions:
        print("No valid transactions to load.")
        return 0

    with connection.cursor() as cursor:

        # 1. Lock and read the current checkpoint.
        cursor.execute(
            """
            SELECT last_processed_id
            FROM warehouse.etl_checkpoint
            WHERE pipeline_name = %s
            FOR UPDATE;
            """,
            (PIPELINE_NAME,),
        )

        result = cursor.fetchone()

        if result is None:
            raise ValueError("Pipeline checkpoint not found.")

        current_checkpoint = result[0]

        # 2. Identify existing transactions.
        existing_by_id, existing_by_reference = identify_existing_transactions(
            cursor, transactions
        )

        new_transactions = []
        duplicate_count = 0

        # 3. Classify incoming transactions.
        for transaction in transactions:

            transaction_id = transaction["transaction_id"]
            reference = transaction["transaction_reference"]

            existing_id_record = existing_by_id.get(transaction_id)
            existing_reference_record = existing_by_reference.get(reference)

            # Case A: Transaction ID already exists.
            if existing_id_record is not None:

                if not is_exact_duplicate(
                    transaction,
                    existing_id_record,
                ):
                    raise ValueError(
                        "Conflicting duplicate transaction ID: " f"{transaction_id}"
                    )

                duplicate_count += 1
                continue

            # Case B: Reference already belongs to another transaction.
            if existing_reference_record is not None:

                raise ValueError(
                    "Transaction reference already belongs to "
                    "another transaction: "
                    f"{reference}"
                )

            # Case C: New transaction behind the checkpoint.
            if transaction_id <= current_checkpoint:

                raise ValueError(
                    "New transaction is at or below the current "
                    f"checkpoint: {transaction_id}"
                )

            # Case D: New transaction.
            new_transactions.append(transaction)

        print(f"Exact duplicates skipped: {duplicate_count}")
        print(f"New transactions to insert: {len(new_transactions)}")

        if not new_transactions:
            print("No new transactions to load.")
            return 0

        # 4. Prepare the fact table insertion.
        insert_query = """
            INSERT INTO warehouse.fact_transactions (
                transaction_id,
                transaction_reference,
                customer_key,
                account_key,
                branch_key,
                date_key,
                channel_key,
                transaction_type_key,
                transaction_status_key,
                counterparty_account_id,
                transaction_timestamp,
                amount,
                currency
            )
            SELECT
                %s,
                %s,
                dc.customer_key,
                da.account_key,
                db.branch_key,
                dd.date_key,
                ch.channel_key,
                tt.transaction_type_key,
                ts.transaction_status_key,
                %s,
                %s,
                %s,
                %s
            FROM source.accounts a
            JOIN source.customers c
                ON a.customer_id = c.customer_id
            JOIN source.branches b
                ON a.branch_id = b.branch_id
            JOIN warehouse.dim_customer dc
                ON c.customer_id = dc.customer_id
                AND dc.is_current = TRUE
            JOIN warehouse.dim_account da
                ON a.account_id = da.account_id
                AND da.is_current = TRUE
            JOIN warehouse.dim_branch db
                ON b.branch_id = db.branch_id
                AND db.is_current = TRUE
            JOIN warehouse.dim_date dd
                ON dd.full_date = %s::DATE
            JOIN warehouse.dim_channel ch
                ON ch.channel_name = %s
            JOIN warehouse.dim_transaction_type tt
                ON tt.transaction_type = %s
            JOIN warehouse.dim_transaction_status ts
                ON ts.transaction_status = %s
            WHERE a.account_id = %s;
        """

        # 5. Insert only new transactions.
        total_loaded = 0

        for transaction in new_transactions:

            parameters = (
                transaction["transaction_id"],
                transaction["transaction_reference"],
                transaction.get("counterparty_account_id"),
                transaction["transaction_date"],
                transaction["amount"],
                transaction["currency"],
                transaction["transaction_date"],
                transaction["channel"],
                transaction["transaction_type"],
                transaction["transaction_status"],
                transaction["account_id"],
            )

            cursor.execute(insert_query, parameters)

            if cursor.rowcount != 1:
                raise ValueError(
                    "Transaction could not be loaded. "
                    f"Transaction ID: {transaction['transaction_id']}. "
                    "Check its dimension mappings."
                )

            total_loaded += cursor.rowcount

    print(f"Successfully inserted: {total_loaded} transactions")

    return total_loaded


def load_transactions(transactions):
    """
    Standalone loader.

    Inserts transactions and advances the checkpoint
    within one database transaction.

    The coordinated pipeline uses
    load_transactions_in_transaction() instead.
    """

    if not transactions:
        print("No transactions to load.")
        return 0

    connection = None

    try:
        connection = get_warehouse_connection()

        total_loaded = load_transactions_in_transaction(
            connection,
            transactions,
        )

        last_processed_id = max(
            transaction["transaction_id"] for transaction in transactions
        )

        update_checkpoint_in_transaction(
            connection,
            last_processed_id,
        )

        connection.commit()

        print(f"Checkpoint advanced to: {last_processed_id}")

        return total_loaded

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print(f"Warehouse loading failed: {error}")
        raise

    finally:

        if connection is not None:
            connection.close()
