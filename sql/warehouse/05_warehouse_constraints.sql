
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 5: WAREHOUSE CONSTRAINTS
-- =====================================================

-- 1. CUSTOMER DIMENSION RULES

ALTER TABLE warehouse.dim_customer
ADD CONSTRAINT chk_customer_effective_dates
CHECK (
    effective_end_date IS NULL
    OR effective_end_date > effective_start_date
);

ALTER TABLE warehouse.dim_customer
ADD CONSTRAINT chk_customer_current_status
CHECK (
    (is_current = TRUE AND effective_end_date IS NULL)
    OR
    (is_current = FALSE AND effective_end_date IS NOT NULL)
);

-- Only one current record per source customer
CREATE UNIQUE INDEX IF NOT EXISTS
idx_dim_customer_current
ON warehouse.dim_customer(customer_id)
WHERE is_current = TRUE;


-- 2. ACCOUNT DIMENSION RULES

ALTER TABLE warehouse.dim_account
ADD CONSTRAINT chk_account_effective_dates
CHECK (
    effective_end_date IS NULL
    OR effective_end_date > effective_start_date
);

ALTER TABLE warehouse.dim_account
ADD CONSTRAINT chk_account_current_status
CHECK (
    (is_current = TRUE AND effective_end_date IS NULL)
    OR
    (is_current = FALSE AND effective_end_date IS NOT NULL)
);

-- Only one current record per source account
CREATE UNIQUE INDEX IF NOT EXISTS
idx_dim_account_current
ON warehouse.dim_account(account_id)
WHERE is_current = TRUE;


-- 3. BRANCH DIMENSION RULES

ALTER TABLE warehouse.dim_branch
ADD CONSTRAINT chk_branch_effective_dates
CHECK (
    effective_end_date IS NULL
    OR effective_end_date > effective_start_date
);

ALTER TABLE warehouse.dim_branch
ADD CONSTRAINT chk_branch_current_status
CHECK (
    (is_current = TRUE AND effective_end_date IS NULL)
    OR
    (is_current = FALSE AND effective_end_date IS NOT NULL)
);

-- Only one current record per source branch
CREATE UNIQUE INDEX IF NOT EXISTS
idx_dim_branch_current
ON warehouse.dim_branch(branch_id)
WHERE is_current = TRUE;


-- 4. DATE DIMENSION VALIDATION

ALTER TABLE warehouse.dim_date
ADD CONSTRAINT chk_date_key_matches_full_date
CHECK (
    date_key = TO_CHAR(full_date, 'YYYYMMDD')::INTEGER
);


-- 5. FACT TRANSACTION VALIDATION

ALTER TABLE warehouse.fact_transactions
ADD CONSTRAINT chk_fact_transaction_amount
CHECK (amount > 0);
