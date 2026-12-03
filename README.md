# FinCore Bank – Financial Data Warehouse

An end-to-end financial data engineering project focused on building a banking data warehouse using Python, PostgreSQL, SQL, Apache Airflow and Power BI.

## Project Overview

FinCore Bank is a simulated banking data engineering project designed to demonstrate the development of a data platform for managing, processing, validating and analyzing financial data.

The project uses synthetic Kenyan banking data to simulate customers, branches, accounts and financial transactions.

The goal is to develop a complete data engineering workflow, from data generation and quality validation to database development, ETL/ELT pipelines, orchestration and business intelligence reporting.

## Project Objectives

- Generate realistic synthetic banking datasets.
- Perform data profiling and quality assessment.
- Develop reusable Python data cleaning pipelines.
- Design a relational database using PostgreSQL.
- Implement database constraints and referential integrity.
- Develop advanced SQL queries for financial analysis.
- Design and implement a dimensional data warehouse.
- Build ETL/ELT pipelines.
- Orchestrate workflows using Apache Airflow.
- Develop analytical dashboards using Power BI.

## Technologies

| Technology | Purpose | Status |
|---|---|---|
| Python | Data generation, profiling and cleaning | Implemented |
| PostgreSQL 16 | Relational database and warehouse development | Implemented |
| SQL | Data validation, transformation and analysis | Implemented |
| Git and GitHub | Version control and documentation | Implemented |
| PostgreSQL FDW | Source-to-warehouse connectivity | Implemented |
| Apache Airflow | Workflow orchestration | Planned |
| Power BI | Business intelligence and visualization | Planned |
| Docker | Containerization | Planned |

## Dataset Overview

The project currently contains four synthetic banking datasets.

| Dataset | Records |
|---|---:|
| Customers | 10,000 |
| Branches | 50 |
| Accounts | 15,000 |
| Transactions | 100,000 |
| **Total** | **125,050** |

The datasets represent a simulated Kenyan banking environment.

---

## Phase 1: Data Generation, Profiling and Cleaning

Generated synthetic banking datasets using Python.

### Activities

- Generated customers, branches, accounts and transactions.
- Performed data profiling to understand dataset structure and quality.
- Identified missing values, duplicates and invalid records.
- Cleaned and validated the datasets.
- Prepared processed data for database loading.

### Data Quality Results

- 10,000 customer records generated and cleaned.
- 50 branch records generated and cleaned.
- 15,000 account records generated and cleaned.
- 100,000 transaction records generated and cleaned.
- No rejected records in the final cleaned datasets.
- Primary key uniqueness and foreign key integrity checks performed.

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
- Loaded 100,000 transactions into the fact table.
- Validated source-to-warehouse relationships.
- Reconciled transaction counts and monetary totals between the source and warehouse.

### Slowly Changing Dimensions

Customer, account and branch dimensions include:

- Effective start dates.
- Effective end dates.
- Current-record indicators.
- Surrogate keys.

These structures prepare the dimensions for SCD Type 2 historical versioning. The current warehouse contains an initial snapshot; ongoing historical change tracking has not yet been implemented.

### Warehouse Data Summary

| Table | Records |
|---|---:|
| `dim_customer` | 10,000 |
| `dim_account` | 15,000 |
| `dim_branch` | 50 |
| `dim_date` | 4,099 |
| `dim_channel` | 5 |
| `dim_transaction_type` | 3 |
| `dim_transaction_status` | 3 |
| `fact_transactions` | 100,000 |

### Source-to-Warehouse Reconciliation

Successfully reconciled the source database against the warehouse.

| Metric | Source | Warehouse |
|---|---:|---:|
| Total transactions | 100,000 | 100,000 |
| Total transaction amount | KES 12,487,652,128.77 | KES 12,487,652,128.77 |

**Transaction Status Validation**

| Status | Source Count | Warehouse Count | Count Difference |
|---|---:|---:|---:|
| Successful | 94,847 | 94,847 | 0 |
| Failed | 4,139 | 4,139 | 0 |
| Pending | 1,014 | 1,014 | 0 |

All transaction counts and monetary totals matched between the source and warehouse.

---

## Project Structure

```text
financial-data-warehouse/
├── data/
│   ├── raw/
│   ├── processed/
│   └── rejected/
├── docs/
│   ├── fincore_bank_erd.drawio
│   ├── fincore_bank_erd.png
│   ├── fincore_bank_star_schema.drawio
│   └── fincore_bank_star_schema.png
├── reports/
│   └── README.md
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
│       └── 12_load_fact_transactions.sql
├── src/
│   ├── generators/
│   ├── profiling/
│   └── cleaning/
├── .gitignore
├── README.md
└── requirements.txt
```

Generated datasets, local environment files and database backups are excluded from version control.

## Getting Started

### Prerequisites

- Python 3.10+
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

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Database Setup

Create the source PostgreSQL database named `fincore_bank` and execute the source database SQL scripts in their documented order.

For the data warehouse:

1. Create the `fincore_warehouse` database.
2. Create the warehouse schema and tables.
3. Configure the PostgreSQL Foreign Data Wrapper connection to the source database.
4. Execute the warehouse SQL scripts in their documented order.

Both databases must be available for the FDW-based loading scripts.

### 5. Generate Datasets

Run the Python generator scripts from the project root. For example:

```bash
python src/generators/customers.py
```

Refer to the individual scripts and their documentation for additional configuration.

## Upcoming Development

The next project phases will focus on:

### Phase 5: ETL/ELT Pipeline Development

- Python-based extraction from PostgreSQL.
- Data transformation and validation.
- Automated loading into warehouse dimensions and fact tables.
- Incremental data loading.
- Error handling and logging.

### Phase 6: Orchestration and Production

- Apache Airflow DAG development.
- Docker-based execution environment.
- Workflow scheduling and monitoring.
- Pipeline reliability and production practices.

### Phase 7: Analytics and Reporting

- Analytical SQL queries.
- Power BI data connections.
- Financial performance dashboards.
- Transaction and customer analysis.

## Disclaimer

This project uses synthetic data for educational and portfolio purposes. It does not contain real customer or banking information and is not affiliated with an actual financial institution.

## Author

Developed as a practical data engineering portfolio project demonstrating Python, PostgreSQL, SQL, data quality engineering, dimensional modeling and analytical development.
