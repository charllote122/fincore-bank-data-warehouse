
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 9: LOAD ACCOUNT DIMENSION
-- =====================================================

INSERT INTO warehouse.dim_account (
    account_id,
    account_number,
    account_type,
    currency,
    opening_date,
    account_status,
    effective_start_date,
    effective_end_date,
    is_current
)

SELECT
    account_id,
    account_number,
    account_type,
    currency,
    opening_date,
    account_status,
    opening_date AS effective_start_date,
    NULL AS effective_end_date,
    TRUE AS is_current

FROM source.accounts;
