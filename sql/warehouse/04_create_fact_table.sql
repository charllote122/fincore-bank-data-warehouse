
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 4: CREATE FACT TABLE
-- TABLE: FACT_TRANSACTIONS
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.fact_transactions (

    -- Warehouse-generated primary key
    transaction_fact_key BIGINT
        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Original transaction identifiers
    transaction_id BIGINT NOT NULL UNIQUE,
    transaction_reference VARCHAR(100) NOT NULL UNIQUE,

    -- Dimension foreign keys
    customer_key BIGINT NOT NULL,
    account_key BIGINT NOT NULL,
    branch_key BIGINT NOT NULL,
    date_key INTEGER NOT NULL,
    channel_key BIGINT NOT NULL,
    transaction_type_key BIGINT NOT NULL,
    transaction_status_key BIGINT NOT NULL,

    -- Original counterparty identifier
    counterparty_account_id BIGINT,

    -- Transaction details and measures
    transaction_timestamp TIMESTAMP NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    currency VARCHAR(10) NOT NULL,

    -- Foreign key relationships
    CONSTRAINT fk_fact_customer
        FOREIGN KEY (customer_key)
        REFERENCES warehouse.dim_customer(customer_key),

    CONSTRAINT fk_fact_account
        FOREIGN KEY (account_key)
        REFERENCES warehouse.dim_account(account_key),

    CONSTRAINT fk_fact_branch
        FOREIGN KEY (branch_key)
        REFERENCES warehouse.dim_branch(branch_key),

    CONSTRAINT fk_fact_date
        FOREIGN KEY (date_key)
        REFERENCES warehouse.dim_date(date_key),

    CONSTRAINT fk_fact_channel
        FOREIGN KEY (channel_key)
        REFERENCES warehouse.dim_channel(channel_key),

    CONSTRAINT fk_fact_transaction_type
        FOREIGN KEY (transaction_type_key)
        REFERENCES warehouse.dim_transaction_type(transaction_type_key),

    CONSTRAINT fk_fact_transaction_status
        FOREIGN KEY (transaction_status_key)
        REFERENCES warehouse.dim_transaction_status(transaction_status_key)

);
