from src.etl.connections import (
    get_source_connection,
    get_warehouse_connection,
)


def get_checkpoint():
    """
    Retrieve the last successfully processed transaction ID
    from the ETL checkpoint table.
    """

    connection = None

    try:
        connection = get_warehouse_connection()

        with connection.cursor() as cursor:
            query = """
                SELECT last_processed_id
                FROM warehouse.etl_checkpoint
                WHERE pipeline_name = %s;
            """

            cursor.execute(query, ("bank_transactions_pipeline",))

            result = cursor.fetchone()

            if result is None:
                raise ValueError("No checkpoint found for bank_transactions_pipeline")

            return result[0]

    except Exception as error:
        print(f"Failed to retrieve checkpoint: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def update_checkpoint(last_processed_id):
    """
    Update the pipeline checkpoint after successful processing.
    """

    connection = None

    try:
        connection = get_warehouse_connection()

        with connection.cursor() as cursor:
            query = """
                UPDATE warehouse.etl_checkpoint
                SET
                    last_processed_id = %s,
                    last_successful_run = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
                WHERE pipeline_name = %s
                  AND last_processed_id <= %s;
            """

            cursor.execute(
                query,
                (
                    last_processed_id,
                    "bank_transactions_pipeline",
                    last_processed_id,
                ),
            )

            if cursor.rowcount == 0:
                raise ValueError(
                    "Checkpoint was not updated. "
                    "Check the pipeline name or transaction ID."
                )

        connection.commit()

        print(f"Checkpoint updated successfully: {last_processed_id}")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print(f"Failed to update checkpoint: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def update_checkpoint_in_transaction(connection, last_processed_id):
    """
    Update the checkpoint using an existing warehouse connection.

    Does not commit independently.
    The caller controls COMMIT or ROLLBACK.
    """

    with connection.cursor() as cursor:
        query = """
            UPDATE warehouse.etl_checkpoint
            SET
                last_processed_id = %s,
                last_successful_run = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            WHERE pipeline_name = %s
              AND last_processed_id <= %s;
        """

        cursor.execute(
            query,
            (
                last_processed_id,
                "bank_transactions_pipeline",
                last_processed_id,
            ),
        )

        if cursor.rowcount != 1:
            raise ValueError(
                "Checkpoint update failed. "
                "The checkpoint may be missing or the new ID "
                "may be older than the saved checkpoint."
            )


def get_last_loaded_transaction_id():
    """
    Retrieve the highest transaction ID already loaded
    into the warehouse.
    """

    connection = None

    try:
        connection = get_warehouse_connection()

        with connection.cursor() as cursor:
            query = """
                SELECT COALESCE(MAX(transaction_id), 0)
                FROM warehouse.fact_transactions;
            """

            cursor.execute(query)

            result = cursor.fetchone()

            last_transaction_id = result[0]

        return last_transaction_id

    except Exception as error:
        print(f"Failed to retrieve watermark: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def extract_transactions(limit=10):
    """
    Extract a sample of transactions from the source database.
    """

    connection = None

    try:
        connection = get_source_connection()

        with connection.cursor() as cursor:
            query = """
                SELECT
                    transaction_id,
                    account_id,
                    counterparty_account_id,
                    transaction_reference,
                    transaction_type,
                    amount,
                    currency,
                    transaction_date,
                    channel,
                    transaction_status
                FROM transactions
                ORDER BY transaction_id
                LIMIT %s;
            """

            cursor.execute(query, (limit,))

            rows = cursor.fetchall()

            columns = [
                description.name
                for description in cursor.description
            ]

            transactions = [
                dict(zip(columns, row))
                for row in rows
            ]

        return transactions

    except Exception as error:
        print(f"Transaction extraction failed: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def extract_transactions_in_batches(batch_size=10000):
    """
    Extract all transactions from the source database
    in manageable batches using a server-side cursor.
    """

    connection = None

    try:
        connection = get_source_connection()

        with connection.cursor(name="transaction_batch_cursor") as cursor:
            query = """
                SELECT
                    transaction_id,
                    account_id,
                    counterparty_account_id,
                    transaction_reference,
                    transaction_type,
                    amount,
                    currency,
                    transaction_date,
                    channel,
                    transaction_status
                FROM transactions
                ORDER BY transaction_id;
            """

            cursor.execute(query)

            columns = [
                description.name
                for description in cursor.description
            ]

            total_extracted = 0

            while True:
                rows = cursor.fetchmany(batch_size)

                if not rows:
                    break

                transactions = [
                    dict(zip(columns, row))
                    for row in rows
                ]

                total_extracted += len(transactions)

                print(
                    f"Extracted batch: {len(transactions)} "
                    f"| Total extracted: {total_extracted}"
                )

                yield transactions

            print(
                f"Batch extraction completed. "
                f"Total extracted: {total_extracted}"
            )

    except Exception as error:
        print(f"Batch extraction failed: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def extract_new_transactions(last_transaction_id, batch_size=10000):
    """
    Extract only transactions with IDs greater than
    the supplied watermark.

    Uses a server-side cursor to retrieve records in batches.
    """

    connection = None

    try:
        connection = get_source_connection()

        with connection.cursor(
            name="incremental_transaction_cursor"
        ) as cursor:

            query = """
                SELECT
                    transaction_id,
                    account_id,
                    counterparty_account_id,
                    transaction_reference,
                    transaction_type,
                    amount,
                    currency,
                    transaction_date,
                    channel,
                    transaction_status
                FROM transactions
                WHERE transaction_id > %s
                ORDER BY transaction_id;
            """

            cursor.execute(query, (last_transaction_id,))

            columns = [
                description.name
                for description in cursor.description
            ]

            total_extracted = 0

            while True:
                rows = cursor.fetchmany(batch_size)

                if not rows:
                    break

                transactions = [
                    dict(zip(columns, row))
                    for row in rows
                ]

                total_extracted += len(transactions)

                print(
                    f"Extracted batch: {len(transactions)} "
                    f"| Total new transactions: {total_extracted}"
                )

                yield transactions

            print(
                f"Incremental extraction completed. "
                f"Total extracted: {total_extracted}"
            )

    except Exception as error:
        print(f"Incremental extraction failed: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()
