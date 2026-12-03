
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 12: LOAD FACT TRANSACTIONS
-- Grain: One row per source banking transaction
-- =====================================================

INSERT INTO warehouse.fact_transactions (
    transaction_id,
    transaction_reference,
    customer_key,
    account_key,
    branch_key,
    date_key,
    channel_key,
    transaction_type_key,
    transaction_status_key,
    counterparty_account_id,
    transaction_timestamp,
    amount,
    currency
)

SELECT
    t.transaction_id,
    t.transaction_reference,

    dc.customer_key,
    da.account_key,
    db.branch_key,
    dd.date_key,
    ch.channel_key,
    tt.transaction_type_key,
    ts.transaction_status_key,

    t.counterparty_account_id,
    t.transaction_date,
    t.amount,
    t.currency

FROM source.transactions t

INNER JOIN source.accounts a
    ON t.account_id = a.account_id

INNER JOIN source.customers c
    ON a.customer_id = c.customer_id

INNER JOIN source.branches b
    ON a.branch_id = b.branch_id

INNER JOIN warehouse.dim_customer dc
    ON c.customer_id = dc.customer_id
    AND dc.is_current = TRUE

INNER JOIN warehouse.dim_account da
    ON a.account_id = da.account_id
    AND da.is_current = TRUE

INNER JOIN warehouse.dim_branch db
    ON b.branch_id = db.branch_id
    AND db.is_current = TRUE

INNER JOIN warehouse.dim_date dd
    ON t.transaction_date::DATE = dd.full_date

INNER JOIN warehouse.dim_channel ch
    ON t.channel = ch.channel_name

INNER JOIN warehouse.dim_transaction_type tt
    ON t.transaction_type = tt.transaction_type

INNER JOIN warehouse.dim_transaction_status ts
    ON t.transaction_status = ts.transaction_status

ON CONFLICT (transaction_id) DO NOTHING;
