
-- ============================================================
-- FINCORE BANK FINANCIAL DATA WAREHOUSE
-- SCRIPT: 03_validation_queries.sql
-- PURPOSE: Validate database records and data integrity
-- ============================================================


-- ============================================================
-- 1. RECORD COUNTS
-- ============================================================

SELECT 'customers' AS table_name, COUNT(*) AS total_records
FROM public.customers

UNION ALL

SELECT 'branches', COUNT(*)
FROM public.branches

UNION ALL

SELECT 'accounts', COUNT(*)
FROM public.accounts

UNION ALL

SELECT 'transactions', COUNT(*)
FROM public.transactions;


-- ============================================================
-- 2. TOTAL NUMBER OF RECORDS
-- ============================================================

SELECT
    (
        (SELECT COUNT(*) FROM public.customers) +
        (SELECT COUNT(*) FROM public.branches) +
        (SELECT COUNT(*) FROM public.accounts) +
        (SELECT COUNT(*) FROM public.transactions)
    ) AS total_database_records;


-- ============================================================
-- 3. PRIMARY KEY DUPLICATE CHECKS
-- ============================================================

SELECT customer_id, COUNT(*)
FROM public.customers
GROUP BY customer_id
HAVING COUNT(*) > 1;

SELECT branch_id, COUNT(*)
FROM public.branches
GROUP BY branch_id
HAVING COUNT(*) > 1;

SELECT account_id, COUNT(*)
FROM public.accounts
GROUP BY account_id
HAVING COUNT(*) > 1;

SELECT transaction_id, COUNT(*)
FROM public.transactions
GROUP BY transaction_id
HAVING COUNT(*) > 1;


-- ============================================================
-- 4. CUSTOMER EMAIL DUPLICATES
-- ============================================================

SELECT email, COUNT(*)
FROM public.customers
GROUP BY email
HAVING COUNT(*) > 1;


-- ============================================================
-- 5. ACCOUNT CUSTOMER FOREIGN KEY VALIDATION
-- ============================================================

SELECT COUNT(*) AS invalid_customer_references
FROM public.accounts a
LEFT JOIN public.customers c
    ON a.customer_id = c.customer_id
WHERE c.customer_id IS NULL;


-- ============================================================
-- 6. ACCOUNT BRANCH FOREIGN KEY VALIDATION
-- ============================================================

SELECT COUNT(*) AS invalid_branch_references
FROM public.accounts a
LEFT JOIN public.branches b
    ON a.branch_id = b.branch_id
WHERE b.branch_id IS NULL;


-- ============================================================
-- 7. TRANSACTION ACCOUNT FOREIGN KEY VALIDATION
-- ============================================================

SELECT COUNT(*) AS invalid_account_references
FROM public.transactions t
LEFT JOIN public.accounts a
    ON t.account_id = a.account_id
WHERE a.account_id IS NULL;


-- ============================================================
-- 8. TRANSACTION COUNTERPARTY FOREIGN KEY VALIDATION
-- ============================================================

SELECT COUNT(*) AS invalid_counterparty_references
FROM public.transactions t
LEFT JOIN public.accounts a
    ON t.counterparty_account_id = a.account_id
WHERE t.counterparty_account_id IS NOT NULL
  AND a.account_id IS NULL;


-- ============================================================
-- 9. NEGATIVE ACCOUNT BALANCES
-- ============================================================

SELECT COUNT(*) AS negative_account_balances
FROM public.accounts
WHERE balance < 0;


-- ============================================================
-- 10. INVALID TRANSACTION AMOUNTS
-- ============================================================

SELECT COUNT(*) AS invalid_transaction_amounts
FROM public.transactions
WHERE amount <= 0;


-- ============================================================
-- 11. INVALID TRANSACTION TYPES
-- ============================================================

SELECT transaction_type, COUNT(*) AS total
FROM public.transactions
WHERE transaction_type NOT IN (
    'Deposit',
    'Withdrawal',
    'Transfer'
)
GROUP BY transaction_type;


-- ============================================================
-- 12. INVALID TRANSACTION STATUSES
-- ============================================================

SELECT transaction_status, COUNT(*) AS total
FROM public.transactions
WHERE transaction_status NOT IN (
    'Successful',
    'Failed',
    'Pending'
)
GROUP BY transaction_status;


-- ============================================================
-- 13. TRANSFER COUNTERPARTY VALIDATION
-- ============================================================

SELECT COUNT(*) AS invalid_transfer_records
FROM public.transactions
WHERE
    (transaction_type = 'Transfer'
        AND counterparty_account_id IS NULL)
    OR
    (transaction_type <> 'Transfer'
        AND counterparty_account_id IS NOT NULL);


-- ============================================================
-- 14. SAME-ACCOUNT TRANSFER VALIDATION
-- ============================================================

SELECT COUNT(*) AS same_account_transfers
FROM public.transactions
WHERE counterparty_account_id = account_id;


-- ============================================================
-- 15. TRANSACTION SUMMARY BY TYPE
-- ============================================================

SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount,
    ROUND(AVG(amount), 2) AS average_amount
FROM public.transactions
GROUP BY transaction_type
ORDER BY total_transactions DESC;


-- ============================================================
-- 16. TRANSACTION SUMMARY BY STATUS
-- ============================================================

SELECT
    transaction_status,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount
FROM public.transactions
GROUP BY transaction_status
ORDER BY total_transactions DESC;


-- ============================================================
-- 17. TRANSACTION SUMMARY BY CHANNEL
-- ============================================================

SELECT
    channel,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount
FROM public.transactions
GROUP BY channel
ORDER BY total_transactions DESC;


-- ============================================================
-- END OF VALIDATION QUERIES
-- ============================================================
