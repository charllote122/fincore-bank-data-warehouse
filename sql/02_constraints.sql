
-- ============================================================
-- FINCORE BANK FINANCIAL DATA WAREHOUSE
-- SCRIPT: 02_constraints.sql
-- PURPOSE: Document and implement database constraints
-- ============================================================

-- NOTE:
-- The constraints below are already included in
-- 01_create_tables.sql.
--
-- This file provides a separate reference for understanding
-- and implementing database integrity rules.
--
-- Do not execute this script against the existing database
-- without checking whether the constraints already exist.


-- ============================================================
-- 1. CUSTOMERS TABLE CONSTRAINTS
-- ============================================================

-- Customer ID must be unique and cannot be NULL.
-- Primary key is defined in 01_create_tables.sql.

-- Email addresses must be unique.
-- UNIQUE constraint is defined in 01_create_tables.sql.

-- Only Active and Inactive customer statuses are allowed.
-- Registration date cannot be earlier than date of birth.
-- Age at registration cannot be negative.


-- ============================================================
-- 2. BRANCHES TABLE CONSTRAINTS
-- ============================================================

-- Branch ID must be unique and cannot be NULL.
-- Primary key is defined in 01_create_tables.sql.

-- Branch codes must be unique.
-- Only Active, Renovation and Closed statuses are allowed.


-- ============================================================
-- 3. ACCOUNTS TABLE CONSTRAINTS
-- ============================================================

-- Account ID must be unique and cannot be NULL.
-- Customer ID must reference an existing customer.
-- Branch ID must reference an existing branch.
-- Account numbers must be unique.

-- Only Savings, Current and Fixed Deposit account types
-- are permitted.

-- Only Active, Dormant and Closed account statuses
-- are permitted.

-- Account balances cannot be negative.
-- Only KES currency is permitted.


-- ============================================================
-- 4. TRANSACTIONS TABLE CONSTRAINTS
-- ============================================================

-- Transaction ID must be unique and cannot be NULL.
-- Account ID must reference an existing account.
-- Counterparty account ID must reference an existing account
-- when provided.

-- Transaction references must be unique.
-- Only Deposit, Withdrawal and Transfer types are allowed.
-- Transaction amounts must be greater than zero.
-- Only KES currency is permitted.

-- Permitted channels:
-- ATM, Agent, Branch, Internet Banking, Mobile Banking.

-- Permitted statuses:
-- Successful, Failed, Pending.

-- Transfers must have a counterparty account.
-- Non-transfer transactions must not have a counterparty.
-- An account cannot transfer money to itself.


-- ============================================================
-- 5. FOREIGN KEY RELATIONSHIPS
-- ============================================================

-- customers.customer_id
--     -> accounts.customer_id

-- branches.branch_id
--     -> accounts.branch_id

-- accounts.account_id
--     -> transactions.account_id

-- accounts.account_id
--     -> transactions.counterparty_account_id
--        (optional relationship)


-- ============================================================
-- END OF CONSTRAINT DOCUMENTATION
-- ============================================================
