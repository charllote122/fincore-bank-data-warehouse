# Use the same Airflow version already available on your machine
FROM apache/airflow:2.8.1

# Switch to the non-root Airflow user
USER airflow

# Install the Docker provider without changing the Airflow version
RUN pip install --no-cache-dir \
    "apache-airflow==2.8.1" \
    "apache-airflow-providers-docker==3.13.0"
