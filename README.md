# FinCore Bank – Financial Data Warehouse

An end-to-end data engineering project that builds a simulated Kenyan banking data platform using Python, PostgreSQL, SQL, Docker and Apache Airflow.

The project demonstrates the complete data engineering workflow: synthetic data generation, data profiling, cleaning, relational database development, dimensional modeling, incremental ETL processing, workflow orchestration, automated testing and source-to-warehouse reconciliation.

## Project Overview

FinCore Bank is a simulated banking environment built to demonstrate practical data engineering skills.

The platform processes synthetic banking data representing customers, branches, accounts and financial transactions. It uses PostgreSQL as the source and warehouse database, Python for ETL processing, Docker for containerization and Apache Airflow for workflow orchestration.

## Project Objectives

- Generate realistic synthetic banking datasets.
- Perform data profiling and quality assessment.
- Develop reusable Python data cleaning pipelines.
- Design relational databases using PostgreSQL.
- Implement database constraints and referential integrity.
- Apply advanced SQL concepts and query optimization.
- Design a dimensional data warehouse using a Star Schema.
- Develop incremental and batch-based ETL pipelines.
- Implement validation, rejection handling and failure recovery.
- Maintain ETL checkpoints and execution logs.
- Containerize ETL execution using Docker.
- Orchestrate ETL workflows using Apache Airflow.
- Prepare the warehouse for business intelligence reporting.

## Technologies

| Technology | Purpose | Status |
|---|---|---|
| Python | Data generation, cleaning and ETL | Implemented |
| PostgreSQL 16 | Source database and data warehouse | Implemented |
| SQL | Database engineering and analysis | Implemented |
| pandas | Data manipulation | Implemented |
| psycopg | Python/PostgreSQL connectivity | Implemented |
| PostgreSQL FDW | Source-to-warehouse connectivity | Implemented |
| pytest | Automated testing | Implemented |
| Docker | Containerized ETL and orchestration environment | Implemented |
| Apache Airflow 2.8.1 | Workflow orchestration and monitoring | Implemented |
| Git and GitHub | Version control and documentation | Implemented |
| Power BI | Business intelligence and visualization | Planned |

## Dataset Overview

The project initially generated four synthetic banking datasets.

| Dataset | Initial records |
|---|---:|
| Customers | 10,000 |
| Branches | 50 |
| Accounts | 15,000 |
| Transactions | 100,000 |
| **Total** | **125,050** |

The datasets represent a simulated Kenyan banking environment.

Additional records with `ETL-` transaction references were introduced during integration, validation and recovery testing. These are test records, not part of the original 100,000 business transactions.

---

## Phase 1: Data Generation, Profiling and Cleaning

**Status: Completed**

Generated synthetic banking datasets using Python and Faker.

### Activities

- Generated customers, branches, accounts and transactions.
- Profiled datasets to understand their structure and quality.
- Identified missing values, duplicates and invalid records.
- Cleaned and normalized inconsistent values.
- Validated primary keys and foreign key relationships.
- Prepared cleaned datasets for PostgreSQL ingestion.

## Phase 2: Database Design and PostgreSQL

**Status: Completed**

Designed and implemented the source banking database using PostgreSQL 16.

### Source database

Database: `fincore_bank`

| Table | Description |
|---|---|
| `customers` | Customer information |
| `branches` | Banking branch information and locations |
| `accounts` | Customer accounts and account details |
| `transactions` | Deposits, withdrawals and transfers |

### Database relationships

- One customer can own multiple accounts.
- One branch can manage multiple accounts.
- One account can have multiple transactions.
- A transaction can optionally reference another account as its counterparty.

Implemented primary keys, foreign keys, constraints and data integrity checks.

## Phase 3: Data Loading and Advanced SQL Engineering

**Status: Completed**

Applied advanced SQL concepts and PostgreSQL database engineering techniques.

### Topics and practical activities

- SQL joins and subqueries.
- Common Table Expressions (CTEs).
- Window functions.
- Aggregate functions and conditional aggregation.
- Indexing strategies.
- B-tree, Hash, GIN, GiST and BRIN indexes.
- Query execution plans using `EXPLAIN` and `EXPLAIN ANALYZE`.
- Sequential scans and index scans.
- Nested Loop, Hash Join and Merge Join.
- Query performance analysis and optimization.
- Database constraints and data integrity.

## Phase 4: Data Warehouse Development

**Status: Completed**

Designed and implemented a dimensional data warehouse using PostgreSQL.

Database: `fincore_warehouse`

Schema: `warehouse`

### Data warehouse architecture

The warehouse follows a Star Schema with one central fact table connected to seven dimension tables.

**Fact table**

| Table | Description |
|---|---|
| `fact_transactions` | Stores individual banking transactions |

**Dimension tables**

| Dimension | Description |
|---|---|
| `dim_customer` | Customer information |
| `dim_account` | Account information |
| `dim_branch` | Branch information and locations |
| `dim_date` | Calendar and date attributes |
| `dim_channel` | Transaction channels |
| `dim_transaction_type` | Transaction types |
| `dim_transaction_status` | Transaction statuses |

### Implementation activities

- Created a separate warehouse database.
- Designed seven dimension tables and one fact table.
- Implemented surrogate keys.
- Applied primary keys, foreign keys and check constraints.
- Created indexes for warehouse queries.
- Prepared customer, account and branch dimensions for SCD Type 2 historical tracking.
- Populated the date dimension using PostgreSQL `GENERATE_SERIES()`.
- Connected the source database using PostgreSQL Foreign Data Wrapper (`postgres_fdw`).
- Loaded dimensions and fact records.
- Validated source-to-warehouse relationships.
- Reconciled transaction counts and monetary totals.

### Slowly Changing Dimensions

Customer, account and branch dimensions include:

- Effective start dates.
- Effective end dates.
- Current-record indicators.
- Surrogate keys.

These structures are SCD Type 2-ready. Full ongoing historical change tracking has not yet been implemented.

### Initial warehouse data summary

| Table | Initial records |
|---|---:|
| `dim_customer` | 10,000 |
| `dim_account` | 15,000 |
| `dim_branch` | 50 |
| `dim_date` | 4,099 |
| `dim_channel` | 5 |
| `dim_transaction_type` | 3 |
| `dim_transaction_status` | 3 |
| `fact_transactions` | 100,000 |

### Source-to-warehouse reconciliation

The original business dataset was reconciled successfully.

| Metric | Source | Warehouse |
|---|---:|---:|
| Business transactions | 100,000 | 100,000 |
| Total transaction amount | KES 12,487,652,128.77 | KES 12,487,652,128.77 |

Both transaction counts and monetary totals matched exactly after excluding additional ETL test records identified by their `ETL-` transaction references.

## Phase 5: Python ETL Pipeline Development

**Status: Completed**

Developed a reusable Python-based ETL pipeline to extract banking transactions from PostgreSQL, transform and validate records, handle rejected transactions and load valid records into the dimensional warehouse.

### ETL workflow

1. Extract new transactions from the source database.
2. Transform and normalize extracted records.
3. Validate transaction records.
4. Separate valid and rejected records.
5. Store rejected records with their rejection reasons.
6. Load valid transactions into the warehouse fact table.
7. Update the ETL checkpoint.
8. Record pipeline execution details.

### Python ETL modules

| Module | Responsibility |
|---|---|
| `config.py` | Environment configuration |
| `connections.py` | Database connections |
| `extract.py` | Incremental extraction and batch processing |
| `transform.py` | Data transformation and normalization |
| `validate.py` | Transaction validation |
| `reject.py` | Rejected transaction storage |
| `load.py` | Transactional warehouse loading and duplicate handling |
| `logger.py` | Pipeline execution logging |
| `pipeline.py` | ETL orchestration and checkpoint management |

### ETL reliability and data integrity

The pipeline supports:

- Incremental extraction using transaction checkpoints.
- Batch-based processing.
- Validation of transaction IDs, amounts, types, statuses and channels.
- Rejection of invalid transactions with recorded reasons.
- Duplicate transaction detection.
- Conflicting duplicate detection.
- Transactional warehouse loading.
- Atomic checkpoint updates.
- Rollback on loading or rejection-storage failures.
- Pipeline execution logging.
- Recovery after failed executions.

### Database monitoring tables

The pipeline uses:

- `warehouse.etl_checkpoint` for tracking incremental processing.
- `warehouse.etl_run_log` for execution history and pipeline status.
- `staging.rejected_transactions` for rejected records.

### Automated testing

The ETL implementation is supported by automated tests using `pytest`.

Test coverage includes:

- Database connectivity.
- Incremental extraction.
- Batch processing.
- Data transformation.
- Data validation.
- New transaction processing.
- Mixed valid and invalid records.
- Duplicate handling.
- Conflicting duplicate handling.
- Partial failure recovery.
- Pipeline integration.
- Warehouse loading failure recovery.

**Previously recorded test result: 59 tests passed.**

Run the test suite using:

```bash
python -m pytest tests/ -v
```

## Phase 6: Docker and Apache Airflow Orchestration

**Status: Implemented and successfully executed**

Containerized the ETL application and integrated it with Apache Airflow to automate and monitor pipeline execution.

### Docker implementation

- Created a Docker image for the Python ETL application.
- Configured the application environment and dependencies.
- Used Docker Compose to manage Airflow services.
- Configured persistent storage for Airflow metadata.
- Configured Docker access for Airflow task execution.
- Enabled communication between the ETL container and PostgreSQL databases.

ETL Docker image:

`fincore-etl:1.0`

### Apache Airflow implementation

Implemented an Airflow DAG named:

`fincore_bank_etl`

The DAG uses the DockerOperator to execute the existing Python ETL application inside a separate Docker container.

### Airflow architecture

1. Airflow scheduler monitors the DAG.
2. The DAG schedules or triggers an ETL task.
3. DockerOperator launches the ETL container.
4. The ETL application connects to the source and warehouse PostgreSQL databases.
5. The pipeline performs incremental processing.
6. Execution results are recorded in the warehouse ETL run log.
7. Airflow records the task execution state.

### Airflow configuration

- Apache Airflow 2.8.1.
- LocalExecutor.
- DockerOperator.
- Docker-based ETL execution.
- PostgreSQL metadata database.
- Airflow PostgreSQL connection management.
- Scheduled DAG execution.
- Task execution monitoring.

### Orchestration verification

Successful scheduled and manual DAG executions were verified.

The latest controlled execution completed successfully, and the DAG was subsequently paused to prevent additional scheduled runs during final project verification.

The Airflow task successfully executed the Dockerized ETL pipeline. The latest ETL run found no new eligible transactions, which was expected because the pipeline checkpoint had already advanced beyond the available new transaction IDs.

## Phase 7: Business Intelligence and Analytics

**Status: Planned**

The next development phase is to connect Power BI to the PostgreSQL warehouse and build an interactive banking analytics dashboard.

### Planned dashboard components

- Executive banking performance overview.
- Total transaction value and transaction volume.
- Successful, failed and pending transaction analysis.
- Transaction trends over time.
- Transaction channel performance.
- Branch performance comparison.
- Customer and account activity analysis.
- Transaction type analysis.
- County-level banking performance.

The dashboard will use the reconciled business dataset and the warehouse dimensional model.

---

## Project Structure

```text
financial-data-warehouse/
│
├── airflow/
│   ├── dags/
│   │   └── fincore_bank_etl.py
│   └── Dockerfile
│
├── docs/
│   ├── fincore_bank_erd.drawio
│   ├── fincore_bank_erd.png
│   ├── fincore_bank_star_schema.drawio
│   └── fincore_bank_star_schema.png
│
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_constraints.sql
│   ├── 03_validation_queries.sql
│   └── warehouse/
│       ├── 01_create_warehouse_database.sql
│       ├── 02_create_warehouse_schema.sql
│       ├── 03_create_dimensions.sql
│       ├── 04_create_fact_table.sql
│       ├── 05_warehouse_constraints.sql
│       ├── 06_populate_dim_date.sql
│       ├── 07_connect_source_database.sql
│       ├── 08_load_dim_customer.sql
│       ├── 09_load_dim_account.sql
│       ├── 10_load_dim_branch.sql
│       ├── 11_validate_fact_source.sql
│       ├── 12_load_fact_transactions.sql
│       ├── 13_create_etl_checkpoint.sql
│       └── 14_create_rejected_transactions.sql
│
├── src/
│   ├── generators/
│   ├── profiling/
│   ├── cleaning/
│   └── etl/
│       ├── config.py
│       ├── connections.py
│       ├── extract.py
│       ├── transform.py
│       ├── validate.py
│       ├── reject.py
│       ├── load.py
│       ├── logger.py
│       └── pipeline.py
│
├── tests/
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── README.md
└── requirements.txt
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 16
- Docker Desktop
- Git
- Apache Airflow environment (configured through Docker Compose)

### 1. Clone the repository

```bash
git clone https://github.com/charllote122/fincore-bank-data-warehouse.git
cd fincore-bank-data-warehouse
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows using Git Bash:

```bash
source .venv/Scripts/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and update the database connection settings.

Never commit the actual `.env` file or expose database credentials.

### 5. Configure PostgreSQL

Create the source database `fincore_bank` and warehouse database `fincore_warehouse`.

Execute the SQL scripts in their documented order. Configure PostgreSQL FDW connectivity before executing the relevant warehouse loading scripts.

### 6. Run automated tests

```bash
python -m pytest tests/ -v
```

### 7. Build the ETL Docker image

```bash
docker build -t fincore-etl:1.0 .
```

### 8. Start the Airflow environment

```bash
docker compose up -d --build
```

Configure the required Airflow PostgreSQL connection before executing the DAG. Review the Airflow configuration and environment variables before running the pipeline.

---

## Skills Demonstrated

This project demonstrates practical experience in:

- Python programming and data processing.
- PostgreSQL database development.
- Advanced SQL and query optimization.
- Relational database design.
- Dimensional data modeling.
- Star Schema architecture.
- Incremental ETL development.
- Data quality validation.
- Error handling and recovery.
- Database transactions and rollback.
- Automated testing with pytest.
- Docker containerization.
- Apache Airflow orchestration.
- Data reconciliation and pipeline monitoring.
- Git and GitHub project management.

## Disclaimer

This project uses synthetic data for educational and portfolio purposes. It does not contain real customer or banking information and is not affiliated with an actual financial institution.

## Author

Developed as a practical data engineering portfolio project demonstrating the design and implementation of an end-to-end financial data warehouse using Python, PostgreSQL, SQL, Docker and Apache Airflow.

**GitHub:** https://github.com/charllote122
