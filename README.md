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
- Build ETL/ELT pipelines.
- Orchestrate workflows using Apache Airflow.
- Develop analytical dashboards using Power BI.

## Technologies

| Technology | Purpose |
|---|---|
| Python | Data generation, profiling and cleaning |
| PostgreSQL | Relational database and warehouse development |
| SQL | Data validation, transformation and analysis |
| Git and GitHub | Version control and project documentation |
| Apache Airflow | Workflow orchestration (planned) |
| Power BI | Business intelligence and visualization (planned) |
| Docker | Containerization (planned) |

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

## Database Design

The relational database consists of four main tables:

- **Customers:** Customer personal and registration information.
- **Branches:** Banking branch information and locations.
- **Accounts:** Customer accounts, account types and balances.
- **Transactions:** Deposits, withdrawals and transfers.

### Entity Relationship Diagram

![FinCore Bank Entity Relationship Diagram](docs/fincore_bank_erd.png)

The database relationships include:

- One customer can own multiple accounts.
- One branch can manage multiple accounts.
- One account can have multiple transactions.
- A transaction can optionally reference another account as its counterparty.

## Project Structure

```text
financial-data-warehouse/
├── data/
│   ├── raw/
│   ├── processed/
│   └── rejected/
├── docs/
│   ├── fincore_bank_erd.drawio
│   └── fincore_bank_erd.png
├── reports/
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_constraints.sql
│   └── 03_validation_queries.sql
├── src/
│   ├── generators/
│   ├── profiling/
│   └── cleaning/
├── .gitignore
└── README.md
```

Generated datasets and local environment files are excluded from version control.

## Implementation Progress

| Phase | Description | Status |
|---|---|---|
| 1 | Data generation, profiling and cleaning | Completed |
| 2 | Relational database design and PostgreSQL implementation | Completed |
| 3 | Data loading and advanced SQL engineering | In progress |
| 4 | Data warehouse development | Planned |
| 5 | ETL/ELT pipeline development | Planned |
| 6 | Workflow orchestration and production | Planned |
| 7 | Analytics and reporting | Planned |

## Current Data Quality Results

- 10,000 customer records generated and cleaned.
- 50 branch records generated and cleaned.
- 15,000 account records generated and cleaned.
- 100,000 transaction records generated and cleaned.
- No rejected records in the final cleaned datasets.
- Primary key uniqueness and foreign key integrity checks performed.

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL
- Git

### Clone the repository

```bash
git clone https://github.com/charllote122/fincore-bank-data-warehouse.git

cd fincore-bank-data-warehouse
```

### Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Install dependencies

Once the project's `requirements.txt` is added:

```bash
pip install -r requirements.txt
```

### Database setup

Create a PostgreSQL database named `fincore_bank`, then execute the SQL scripts in the `sql/` directory in their documented order.

### Generate datasets

Run the Python generator scripts from the project root. For example:

```bash
python src/generators/customers.py
```

Refer to the individual scripts and their documentation for additional configuration.

## Disclaimer

This project uses synthetic data for educational and portfolio purposes. It does not contain real customer or banking information and is not affiliated with an actual financial institution.

## Author

Developed as a practical data engineering portfolio project demonstrating Python, PostgreSQL, SQL, data quality engineering and analytical development.