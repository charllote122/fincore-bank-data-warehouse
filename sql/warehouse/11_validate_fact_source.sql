
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 11: VALIDATE FACT TABLE SOURCE JOINS
-- =====================================================

SELECT
    COUNT(*) AS total_source_transactions,

    COUNT(*) FILTER (
        WHERE a.account_id IS NULL
    ) AS missing_accounts,

    COUNT(*) FILTER (
        WHERE c.customer_id IS NULL
    ) AS missing_customers,

    COUNT(*) FILTER (
        WHERE b.branch_id IS NULL
    ) AS missing_branches,

    COUNT(*) FILTER (
        WHERE dc.customer_key IS NULL
    ) AS missing_customer_keys,

    COUNT(*) FILTER (
        WHERE da.account_key IS NULL
    ) AS missing_account_keys,

    COUNT(*) FILTER (
        WHERE db.branch_key IS NULL
    ) AS missing_branch_keys,

    COUNT(*) FILTER (
        WHERE dd.date_key IS NULL
    ) AS missing_date_keys,

    COUNT(*) FILTER (
        WHERE ch.channel_key IS NULL
    ) AS missing_channel_keys,

    COUNT(*) FILTER (
        WHERE tt.transaction_type_key IS NULL
    ) AS missing_type_keys,

    COUNT(*) FILTER (
        WHERE ts.transaction_status_key IS NULL
    ) AS missing_status_keys

FROM source.transactions t

LEFT JOIN source.accounts a
    ON t.account_id = a.account_id

LEFT JOIN source.customers c
    ON a.customer_id = c.customer_id

LEFT JOIN source.branches b
    ON a.branch_id = b.branch_id

LEFT JOIN warehouse.dim_customer dc
    ON c.customer_id = dc.customer_id
    AND dc.is_current = TRUE

LEFT JOIN warehouse.dim_account da
    ON a.account_id = da.account_id
    AND da.is_current = TRUE

LEFT JOIN warehouse.dim_branch db
    ON b.branch_id = db.branch_id
    AND db.is_current = TRUE

LEFT JOIN warehouse.dim_date dd
    ON t.transaction_date::DATE = dd.full_date

LEFT JOIN warehouse.dim_channel ch
    ON t.channel = ch.channel_name

LEFT JOIN warehouse.dim_transaction_type tt
    ON t.transaction_type = tt.transaction_type

LEFT JOIN warehouse.dim_transaction_status ts
    ON t.transaction_status = ts.transaction_status;
