from src.etl.connections import get_warehouse_connection

from src.etl.extract import (
    get_checkpoint,
    extract_new_transactions,
    update_checkpoint_in_transaction,
)

from src.etl.validate import (
    validate_transactions,
    get_validation_summary,
)

from src.etl.transform import transform_transactions

from src.etl.reject import (
    save_rejected_transactions_in_transaction,
)

from src.etl.load import (
    load_transactions_in_transaction,
)

from src.etl.logger import (
    start_pipeline_log,
    finish_pipeline_log,
    fail_pipeline_log,
)


PIPELINE_NAME = "bank_transactions_pipeline"


def run_pipeline(batch_size=10000):
    """
    Execute the FinCore Bank ETL pipeline.

    Processing sequence:
        1. Start execution log.
        2. Read checkpoint.
        3. Extract new transactions.
        4. Handle empty extraction.
        5. Validate source transactions.
        6. Transform valid transactions.
        7. Generate validation summary.
        8. Find highest extracted transaction ID.
        9. Open warehouse connection.
        10. Lock checkpoint row.
        11. Check for concurrent pipeline execution.
        12. Save rejected transactions.
        13. Load transformed valid transactions.
        14. Advance checkpoint.
        15. Commit warehouse transaction.
        16. Record successful execution.

    Warehouse loading, rejection storage and checkpoint
    advancement are performed within one database transaction.
    """

    print("=" * 55)
    print("FINCORE BANK ETL PIPELINE")
    print("=" * 55)

    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")

    run_id = None
    connection = None

    extracted_count = 0
    valid_count = 0
    rejected_count = 0
    loaded_count = 0

    last_extracted_checkpoint = None
    highest_extracted_id = None
    final_checkpoint = None

    try:

        # STEP 1: Create a pipeline execution log.
        run_id = start_pipeline_log()

        # STEP 2: Read the current checkpoint.
        last_extracted_checkpoint = get_checkpoint()

        print(f"Current checkpoint: {last_extracted_checkpoint}")

        # STEP 3: Extract and flatten transaction batches.
        transactions = [
            transaction
            for batch in extract_new_transactions(
                last_transaction_id=last_extracted_checkpoint,
                batch_size=batch_size,
            )
            for transaction in batch
        ]

        extracted_count = len(transactions)

        print(f"Extracted transactions: {extracted_count}")

        # STEP 4: Handle empty extraction.
        if not transactions:

            finish_pipeline_log(
                run_id=run_id,
                extracted_records=0,
                valid_records=0,
                rejected_records=0,
                loaded_records=0,
            )

            print("No new transactions to process.")

            return {
                "status": "success",
                "extracted": 0,
                "loaded": 0,
                "rejected": 0,
                "checkpoint": last_extracted_checkpoint,
                "run_id": run_id,
            }

        # STEP 5: Validate original source transactions.
        valid_records, rejected_records = validate_transactions(
            transactions
        )

        # STEP 6: Transform valid transactions only.
        #
        # Rejected records remain unchanged so their original
        # source values can be preserved for auditing.
        valid_records = transform_transactions(valid_records)

        valid_count = len(valid_records)
        rejected_count = len(rejected_records)

        print(f"Valid records: {valid_count}")
        print(f"Rejected records: {rejected_count}")

        # STEP 7: Generate validation summary.
        summary = get_validation_summary(
            valid_records,
            rejected_records,
        )

        print("\nVALIDATION SUMMARY")
        print(summary)

        # STEP 8: Find the highest extracted transaction ID.
        #
        # Use original extracted records rather than transformed
        # records because the checkpoint tracks source transactions.
        highest_extracted_id = max(
            transaction["transaction_id"]
            for transaction in transactions
        )

        # STEP 9: Open warehouse connection.
        connection = get_warehouse_connection()

        # STEP 10: Lock checkpoint row.
        with connection.cursor() as cursor:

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

        # STEP 11: Protect against concurrent pipeline runs.
        if current_checkpoint != last_extracted_checkpoint:

            raise ValueError(
                "Checkpoint changed during extraction. "
                "Retry the pipeline."
            )

        # STEP 12: Save rejected source transactions.
        #
        # These records have not been transformed.
        save_rejected_transactions_in_transaction(
            connection,
            rejected_records,
        )

        # STEP 13: Load transformed valid transactions.
        loaded_count = load_transactions_in_transaction(
            connection,
            valid_records,
        )

        # STEP 14: Advance checkpoint only when necessary.
        #
        # A replayed exact duplicate may have an ID below
        # the current checkpoint. Such a replay must not
        # cause a backward checkpoint update.

        if highest_extracted_id > current_checkpoint:

            update_checkpoint_in_transaction(
                connection,
                highest_extracted_id,
            )

            final_checkpoint = highest_extracted_id

            print(f"Checkpoint advanced to: {final_checkpoint}")

        else:

            final_checkpoint = current_checkpoint

            print(
                "Checkpoint unchanged. "
                "Extracted records are already at or below "
                "the current checkpoint."
            )

        # STEP 15: Commit warehouse changes.
        #
        # Rejected records, fact table inserts and checkpoint
        # advancement are committed together.
        connection.commit()

        print("\nPIPELINE RESULTS")
        print(f"Run ID: {run_id}")
        print(f"Extracted: {extracted_count}")
        print(f"Valid: {valid_count}")
        print(f"Loaded: {loaded_count}")
        print(f"Rejected: {rejected_count}")
        print(f"Checkpoint: {final_checkpoint}")

        # STEP 16: Record successful execution.
        finish_pipeline_log(
            run_id=run_id,
            extracted_records=extracted_count,
            valid_records=valid_count,
            rejected_records=rejected_count,
            loaded_records=loaded_count,
        )

        print("\nPipeline completed successfully.")

        return {
            "status": "success",
            "extracted": extracted_count,
            "loaded": loaded_count,
            "rejected": rejected_count,
            "checkpoint": final_checkpoint,
            "run_id": run_id,
        }

    except Exception as error:

        # Roll back uncommitted warehouse changes.
        if connection is not None:
            connection.rollback()

        print("\nPIPELINE FAILED")
        print(f"Reason: {error}")
        print("Warehouse changes rolled back.")

        # Record pipeline failure separately.
        if run_id is not None:

            try:

                fail_pipeline_log(
                    run_id=run_id,
                    error_message=str(error),
                )

            except Exception as logging_error:

                print(
                    "Could not record pipeline failure: "
                    f"{logging_error}"
                )

        raise

    finally:

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    run_pipeline()
