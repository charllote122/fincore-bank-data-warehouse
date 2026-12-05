# FinCore Bank – Financial Data Warehouse

An end-to-end financial data engineering project focused on building a banking data warehouse using Python, PostgreSQL and SQL, with planned extensions for Apache Airflow, Docker and Power BI.

## Project Overview

FinCore Bank is a simulated banking data engineering project designed to demonstrate the development of a data platform for managing, processing, validating and analyzing financial data.

The project uses synthetic Kenyan banking data to simulate customers, branches, accounts and financial transactions.

The goal is to develop a complete data engineering workflow, from data generation and quality validation to relational database development, dimensional modeling, ETL pipeline development, workflow orchestration and business intelligence reporting.

## Project Objectives

- Generate realistic synthetic banking datasets.
- Perform data profiling and quality assessment.
- Develop reusable Python data cleaning pipelines.
- Design relational databases using PostgreSQL.
- Implement database constraints and referential integrity.
- Develop advanced SQL queries for financial analysis.
- Design and implement a dimensional data warehouse.
- Build incremental ETL pipelines.
- Implement data validation, rejection handling and error recovery.
- Monitor pipeline execution and maintain ETL checkpoints.
- Orchestrate workflows using Apache Airflow.
- Develop analytical dashboards using Power BI.

## Technologies

| Technology | Purpose | Status |
|---|---|---|
| Python | Data generation, profiling, cleaning and ETL | Implemented |
| PostgreSQL 16 | Source database and data warehouse | Implemented |
| SQL | Database engineering, transformations and analysis | Implemented |
| psycopg | Python-to-PostgreSQL connectivity | Implemented |
| PostgreSQL FDW | Source-to-warehouse connectivity | Implemented |
| Git and GitHub | Version control and documentation | Implemented |
| Apache Airflow | Workflow orchestration | Planned |
| Docker | Containerized orchestration environment | Planned |
| Power BI | Business intelligence and visualization | Planned |

## Dataset Overview

The project initially generated four synthetic banking datasets.

| Dataset | Records |
|---|---:|
| Customers | 10,000 |
| Branches | 50 |
| Accounts | 15,000 |
| Transactions | 100,000 |
| **Total** | **125,050** |

The datasets represent a simulated Kenyan banking environment.

Additional transactions were introduced during ETL integration and reliability testing.

---

## Phase 1: Data Generation, Profiling and Cleaning

Generated synthetic banking datasets using Python.

### Activities

- Generated customers, branches, accounts and transactions.
- Performed data profiling to understand dataset structure and quality.
- Identified missing values, duplicates and invalid records.
- Cleaned and validated the datasets.
- Prepared processed data for database loading.

### Data Quality Activities

- Generated 10,000 customer records.
- Generated 50 branch records.
- Generated 15,000 account records.
- Generated 100,000 transaction records.
- Performed primary key uniqueness and foreign key integrity checks.
- Prepared cleaned datasets for PostgreSQL ingestion.

## Phase 2: Database Design and PostgreSQL

Designed and implemented a relational banking database using PostgreSQL.

### Source Database Tables

| Table | Description |
|---|---|
| `customers` | Customer personal and registration information |
| `branches` | Banking branch information and locations |
| `accounts` | Customer accounts, account types and balances |
| `transactions` | Deposits, withdrawals and transfers |

### Source Database Entity Relationship Diagram

![FinCore Bank Entity Relationship Diagram](docs/fincore_bank_erd.png)

### Database Relationships

- One customer can own multiple accounts.
- One branch can manage multiple accounts.
- One account can have multiple transactions.
- A transaction can optionally reference another account as its counterparty.

## Phase 3: Data Loading and Advanced SQL Engineering

Implemented database loading, validation and advanced SQL operations using PostgreSQL.

### Topics and Practical Activities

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

### Practical SQL Engineering

Analyzed query execution plans, compared different join strategies, examined index usage and optimized analytical queries against the banking transaction dataset.

## Phase 4: Data Warehouse Development

Designed and implemented a dimensional data warehouse for FinCore Bank using PostgreSQL.

The warehouse follows a **Star Schema** architecture consisting of one central fact table connected to seven dimension tables.

### Data Warehouse Architecture

**Fact Table**

| Table | Description |
|---|---|
| `fact_transactions` | Stores one record per individual banking transaction |

**Dimension Tables**

| Dimension | Description |
|---|---|
| `dim_customer` | Customer information and attributes |
| `dim_account` | Bank account information |
| `dim_branch` | Branch information and locations |
| `dim_date` | Calendar and date attributes |
| `dim_channel` | Transaction channels |
| `dim_transaction_type` | Transaction types |
| `dim_transaction_status` | Transaction statuses |

### Data Warehouse Star Schema Diagram

The Star Schema places `fact_transactions` at the centre, connected to seven dimension tables through foreign-key relationships.

![FinCore Bank Star Schema](docs/fincore_bank_star_schema.png)

The model uses a grain of one row per individual source banking transaction.

### Implementation Activities

- Created a separate PostgreSQL database named `fincore_warehouse`.
- Created a dedicated `warehouse` schema.
- Designed and implemented seven dimension tables and one fact table.
- Implemented surrogate keys using PostgreSQL identity columns.
- Applied primary keys, foreign keys, unique constraints and check constraints.
- Created indexes to enforce current-row uniqueness for selected dimensions.
- Implemented SCD Type 2-ready structures for customer, account and branch dimensions.
- Populated the date dimension using PostgreSQL `GENERATE_SERIES()`.
- Connected the source database using PostgreSQL Foreign Data Wrapper (`postgres_fdw`).
- Loaded dimension records from the source database.
- Loaded the initial 100,000 transactions into the fact table.
- Validated source-to-warehouse relationships.
- Reconciled transaction counts and monetary totals between the source and warehouse.

### Slowly Changing Dimensions

Customer, account and branch dimensions include:

- Effective start dates.
- Effective end dates.
- Current-record indicators.
- Surrogate keys.

These structures prepare the dimensions for SCD Type 2 historical versioning. The current warehouse contains an initial snapshot; ongoing historical change tracking has not yet been implemented.

### Initial Warehouse Data Summary

| Table | Initial Records |
|---|---:|
| `dim_customer` | 10,000 |
| `dim_account` | 15,000 |
| `dim_branch` | 50 |
| `dim_date` | 4,099 |
| `dim_channel` | 5 |
| `dim_transaction_type` | 3 |
| `dim_transaction_status` | 3 |
| `fact_transactions` | 100,000 |

### Initial Source-to-Warehouse Reconciliation

The initial 100,000 transactions were reconciled successfully.

| Metric | Source | Warehouse |
|---|---:|---:|
| Total transactions | 100,000 | 100,000 |
| Total transaction amount | KES 12,487,652,128.77 | KES 12,487,652,128.77 |

All initial transaction counts and monetary totals matched.

---

## Phase 5: ETL Pipeline Development

**Status: Completed**

Developed a reusable Python-based ETL pipeline to extract banking transactions from the source PostgreSQL database, transform and validate records, handle rejected transactions and load valid data into the dimensional warehouse.

The pipeline supports incremental extraction, checkpoint management, transactional loading, duplicate detection, logging and failure recovery.

### ETL Architecture

The pipeline follows an ETL (Extract, Transform, Load) approach:

1. Extract new transactions from the source database.
2. Transform and normalize extracted records.
3. Validate transaction records using Python.
4. Separate valid and rejected records.
5. Store rejected transactions with their rejection reasons.
6. Load valid transactions into the warehouse fact table.
7. Update the ETL checkpoint.
8. Record pipeline execution details.

### Python ETL Modules

| Module | Responsibility |
|---|---|
| `config.py` | Environment configuration |
| `connections.py` | Source and warehouse database connections |
| `extract.py` | Incremental extraction and batch processing |
| `transform.py` | Data transformation and normalization |
| `validate.py` | Transaction data quality validation |
| `reject.py` | Rejected transaction storage |
| `load.py` | Transactional warehouse loading and duplicate handling |
| `logger.py` | Pipeline execution logging |
| `pipeline.py` | ETL pipeline orchestration and checkpoint management |

### ETL Reliability and Data Integrity

The pipeline includes reliability features designed to protect warehouse consistency.

- Incremental extraction using transaction checkpoints.
- Batch-based transaction processing.
- Validation of transaction IDs, amounts, types, statuses and channels.
- Rejection of invalid transactions with recorded reasons.
- Duplicate transaction detection.
- Conflicting duplicate detection.
- Transactional warehouse loading.
- Atomic checkpoint updates.
- Rollback on warehouse loading or rejection-storage failures.
- Pipeline execution logging and failure tracking.
- Recovery after failed pipeline executions.

### Automated Testing

The ETL implementation is supported by automated tests using `pytest`.

Current test coverage includes:

| Test module | Testing area |
|---|---|
| `test_connections.py` | Database connectivity |
| `test_extraction.py` | Incremental and batch extraction |
| `test_transform.py` | Data transformation |
| `test_validation.py` | Data validation |
| `test_new_transaction.py` | New transaction processing |
| `test_partial_failure_recovery.py` | Partial failure recovery |
| `test_pipeline_conflicting_duplicate.py` | Conflicting duplicates |
| `test_pipeline_duplicate.py` | Duplicate handling |
| `test_pipeline_integration.py` | Pipeline integration |
| `test_pipeline_mixed_records.py` | Mixed valid and invalid records |

**Latest test result: 59 tests passed.**

Run the test suite using:

```bash
python -m pytest tests/ -v
```

---

## Project Structure

```text
financial-data-warehouse/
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
│   │   ├── accounts.py
│   │   ├── branches.py
│   │   ├── customers.py
│   │   └── transactions.py
│   │
│   ├── profiling/
│   │   ├── analyze_rejections.py
│   │   ├── profile_accounts.py
│   │   ├── profile_branches.py
│   │   ├── profile_customers.py
│   │   └── profile_transactions.py
│   │
│   ├── cleaning/
│   │   ├── clean_accounts.py
│   │   ├── clean_branches.py
│   │   ├── clean_customers.py
│   │   └── clean_transactions.py
│   │
│   └── etl/
│       ├── __init__.py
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
│   ├── __init__.py
│   ├── test_connections.py
│   ├── test_extraction.py
│   ├── test_new_transaction.py
│   ├── test_partial_failure_recovery.py
│   ├── test_pipeline_conflicting_duplicate.py
│   ├── test_pipeline_duplicate.py
│   ├── test_pipeline_integration.py
│   ├── test_pipeline_mixed_records.py
│   ├── test_transform.py
│   └── test_validation.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 16
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/charllote122/fincore-bank-data-warehouse.git
cd fincore-bank-data-warehouse
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows using Git Bash:

```bash
source .venv/Scripts/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and update the database credentials.

Never commit your actual `.env` file.

### 5. Configure PostgreSQL

Create the source database `fincore_bank` and warehouse database `fincore_warehouse`.

Execute the SQL scripts in their documented order. Configure PostgreSQL FDW connectivity between the databases before running the relevant warehouse loading scripts.

### 6. Run Automated Tests

```bash
python -m pytest tests/ -v
```

---

## Upcoming Development

### Phase 6: Workflow Orchestration

- Develop Apache Airflow DAGs.
- Integrate the Python ETL pipeline with Airflow.
- Configure Docker-based execution.
- Schedule and monitor pipeline runs.
- Implement production-oriented orchestration practices.

### Phase 7: Analytics and Reporting

- Develop analytical SQL queries.
- Connect Power BI to the warehouse.
- Build financial performance dashboards.
- Analyze transaction trends, customer activity and branch performance.

## Disclaimer

This project uses synthetic data for educational and portfolio purposes. It does not contain real customer or banking information and is not affiliated with an actual financial institution.

## Author

Developed as a practical data engineering portfolio project demonstrating Python, PostgreSQL, advanced SQL, dimensional modeling, ETL pipeline development, data validation and pipeline reliability.
