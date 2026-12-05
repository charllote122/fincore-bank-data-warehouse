from src.etl.connections import get_warehouse_connection

PIPELINE_NAME = "bank_transactions_pipeline"


def start_pipeline_log():
    """
    Create a new execution record when the pipeline starts.
    Returns the generated run_id.
    """

    connection = None

    try:
        connection = get_warehouse_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO warehouse.etl_run_log (
                    pipeline_name,
                    pipeline_status
                )
                VALUES (%s, %s)
                RETURNING run_id;
                """,
                (PIPELINE_NAME, "Running"),
            )

            run_id = cursor.fetchone()[0]

        connection.commit()

        print(f"Pipeline run started. Run ID: {run_id}")

        return run_id

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print(f"Could not create pipeline log: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def finish_pipeline_log(
    run_id,
    extracted_records,
    valid_records,
    rejected_records,
    loaded_records,
):
    """
    Mark a pipeline execution as successful
    and save its processing statistics.
    """

    connection = None

    try:
        connection = get_warehouse_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE warehouse.etl_run_log
                SET
                    end_time = CURRENT_TIMESTAMP,
                    extracted_records = %s,
                    valid_records = %s,
                    rejected_records = %s,
                    loaded_records = %s,
                    pipeline_status = 'Success',
                    error_message = NULL
                WHERE run_id = %s
                  AND pipeline_status = 'Running';
                """,
                (
                    extracted_records,
                    valid_records,
                    rejected_records,
                    loaded_records,
                    run_id,
                ),
            )

            if cursor.rowcount != 1:
                raise ValueError(f"Could not finish pipeline log {run_id}.")

        connection.commit()

        print(f"Pipeline run {run_id} marked successful.")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print(f"Could not update successful pipeline log: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()


def fail_pipeline_log(run_id, error_message):
    """
    Mark a pipeline execution as failed
    and save its error message.
    """

    connection = None

    try:
        connection = get_warehouse_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE warehouse.etl_run_log
                SET
                    end_time = CURRENT_TIMESTAMP,
                    pipeline_status = 'Failed',
                    error_message = %s
                WHERE run_id = %s
                  AND pipeline_status = 'Running';
                """,
                (str(error_message), run_id),
            )

            if cursor.rowcount != 1:
                raise ValueError(f"Could not mark pipeline log {run_id} as failed.")

        connection.commit()

        print(f"Pipeline run {run_id} marked as failed.")

    except Exception as error:
        if connection is not None:
            connection.rollback()

        print(f"Could not update failed pipeline log: {error}")
        raise

    finally:
        if connection is not None:
            connection.close()
