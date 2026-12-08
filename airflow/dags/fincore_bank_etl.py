from datetime import datetime, timedelta

from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator


default_args = {
    "owner": "fincore",
    "depends_on_past": False,
    "retries": 0,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="fincore_bank_etl",
    default_args=default_args,
    description="Orchestrates the FinCore Bank ETL pipeline using Docker",
    start_date=datetime(2026, 12, 5),
    schedule_interval="@daily",
    catchup=False,
    is_paused_upon_creation=True,
    tags=["fincore", "etl", "data-engineering"],
) as dag:

    run_fincore_etl = DockerOperator(
        task_id="run_fincore_etl",
        image="fincore-etl:1.0",
        container_name="fincore-etl-airflow-run",
        api_version="auto",
        auto_remove=True,
        command="python -m src.etl.pipeline",
        docker_url="unix://var/run/docker.sock",
        network_mode="bridge",
        mount_tmp_dir=False,
        environment={
            "DB_HOST": "{{ conn.fincore_postgres.host }}",
            "DB_PORT": "{{ conn.fincore_postgres.port }}",
            "DB_USER": "{{ conn.fincore_postgres.login }}",
            "DB_PASSWORD": "{{ conn.fincore_postgres.password }}",
            "SOURCE_DB_NAME": "fincore_bank",
            "WAREHOUSE_DB_NAME": "fincore_warehouse",
        },
    )
