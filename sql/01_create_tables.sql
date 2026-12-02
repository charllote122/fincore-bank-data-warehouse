
-- ============================================================
-- FINCORE BANK FINANCIAL DATA WAREHOUSE
-- DATABASE: fincore_bank
-- SCRIPT: 01_create_tables.sql
-- PURPOSE: Create the four relational database tables
-- ============================================================

-- 1. CUSTOMERS TABLE
CREATE TABLE IF NOT EXISTS public.customers (
    customer_id BIGINT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    gender VARCHAR(20),
    date_of_birth DATE NOT NULL,
    registration_date DATE NOT NULL,
    county VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    customer_status VARCHAR(20) NOT NULL,
    age_at_registration SMALLINT NOT NULL,

    CONSTRAINT chk_customer_status
        CHECK (customer_status IN ('Active', 'Inactive')),

    CONSTRAINT chk_customer_registration_date
        CHECK (registration_date >= date_of_birth),

    CONSTRAINT chk_customer_age
        CHECK (age_at_registration >= 0)
);


-- 2. BRANCHES TABLE
CREATE TABLE IF NOT EXISTS public.branches (
    branch_id BIGINT PRIMARY KEY,
    branch_name VARCHAR(150) NOT NULL,
    branch_code VARCHAR(20) NOT NULL UNIQUE,
    county VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    opened_date DATE NOT NULL,
    branch_status VARCHAR(20) NOT NULL,

    CONSTRAINT chk_branch_status
        CHECK (branch_status IN ('Active', 'Renovation', 'Closed'))
);


-- 3. ACCOUNTS TABLE
CREATE TABLE IF NOT EXISTS public.accounts (
    account_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    branch_id BIGINT NOT NULL,
    account_number VARCHAR(30) NOT NULL UNIQUE,
    account_type VARCHAR(30) NOT NULL,
    currency CHAR(3) NOT NULL,
    opening_date DATE NOT NULL,
    balance NUMERIC(14,2) NOT NULL,
    account_status VARCHAR(20) NOT NULL,

    CONSTRAINT fk_account_customer
        FOREIGN KEY (customer_id)
        REFERENCES public.customers(customer_id),

    CONSTRAINT fk_account_branch
        FOREIGN KEY (branch_id)
        REFERENCES public.branches(branch_id),

    CONSTRAINT chk_account_type
        CHECK (account_type IN ('Savings', 'Current', 'Fixed Deposit')),

    CONSTRAINT chk_account_status
        CHECK (account_status IN ('Active', 'Dormant', 'Closed')),

    CONSTRAINT chk_account_balance
        CHECK (balance >= 0),

    CONSTRAINT chk_account_currency
        CHECK (currency = 'KES')
);


-- 4. TRANSACTIONS TABLE
CREATE TABLE IF NOT EXISTS public.transactions (
    transaction_id BIGINT PRIMARY KEY,
    account_id BIGINT NOT NULL,
    counterparty_account_id BIGINT,
    transaction_reference VARCHAR(50) NOT NULL UNIQUE,
    transaction_type VARCHAR(20) NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    currency CHAR(3) NOT NULL,
    transaction_date TIMESTAMP NOT NULL,
    channel VARCHAR(30) NOT NULL,
    transaction_status VARCHAR(20) NOT NULL,

    CONSTRAINT fk_transaction_account
        FOREIGN KEY (account_id)
        REFERENCES public.accounts(account_id),

    CONSTRAINT fk_transaction_counterparty
        FOREIGN KEY (counterparty_account_id)
        REFERENCES public.accounts(account_id),

    CONSTRAINT chk_transaction_type
        CHECK (transaction_type IN ('Deposit', 'Withdrawal', 'Transfer')),

    CONSTRAINT chk_transaction_amount
        CHECK (amount > 0),

    CONSTRAINT chk_transaction_currency
        CHECK (currency = 'KES'),

    CONSTRAINT chk_transaction_channel
        CHECK (channel IN (
            'ATM',
            'Agent',
            'Branch',
            'Internet Banking',
            'Mobile Banking'
        )),

    CONSTRAINT chk_transaction_status
        CHECK (transaction_status IN ('Successful', 'Failed', 'Pending')),

    CONSTRAINT chk_transfer_counterparty
        CHECK (
            (transaction_type = 'Transfer' AND counterparty_account_id IS NOT NULL)
            OR
            (transaction_type <> 'Transfer' AND counterparty_account_id IS NULL)
        ),

    CONSTRAINT chk_different_accounts
        CHECK (
            counterparty_account_id IS NULL
            OR counterparty_account_id <> account_id
        )
);
