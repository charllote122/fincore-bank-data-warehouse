-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 3: CREATE DIMENSION TABLES
-- TABLE 1: DIM_CUSTOMER
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_customer (

    -- Warehouse-generated unique identifier
    customer_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Original customer identifier from fincore_bank
    customer_id BIGINT NOT NULL,

    -- Customer details
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    gender VARCHAR(20),
    date_of_birth DATE NOT NULL,
    registration_date DATE NOT NULL,
    county VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    customer_status VARCHAR(20) NOT NULL,

    -- SCD Type 2 historical tracking
    effective_start_date DATE NOT NULL,
    effective_end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE

);



-- =====================================================
-- TABLE 2: DIM_ACCOUNT
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_account (

    -- Warehouse-generated primary key
    account_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Original account identifier
    account_id BIGINT NOT NULL,

    -- Account details
    account_number VARCHAR(30) NOT NULL,
    account_type VARCHAR(30) NOT NULL,
    currency VARCHAR(10) NOT NULL,
    opening_date DATE NOT NULL,
    account_status VARCHAR(20) NOT NULL,

    -- SCD Type 2 historical tracking
    effective_start_date DATE NOT NULL,
    effective_end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE

);


-- =====================================================
-- TABLE 3: DIM_BRANCH
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_branch (

    -- Warehouse-generated primary key
    branch_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Original branch identifier
    branch_id BIGINT NOT NULL,

    -- Branch details
    branch_code VARCHAR(20) NOT NULL,
    branch_name VARCHAR(150) NOT NULL,
    county VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    opened_date DATE NOT NULL,
    branch_status VARCHAR(20) NOT NULL,

    -- SCD Type 2 historical tracking
    effective_start_date DATE NOT NULL,
    effective_end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE

);

-- =====================================================
-- TABLE 4: DIM_DATE
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_date (

    -- Date-based primary key: YYYYMMDD
    date_key INTEGER PRIMARY KEY,

    -- Actual calendar date
    full_date DATE NOT NULL UNIQUE,

    -- Calendar attributes
    day SMALLINT NOT NULL,
    day_name VARCHAR(15) NOT NULL,
    month SMALLINT NOT NULL,
    month_name VARCHAR(15) NOT NULL,
    quarter SMALLINT NOT NULL,
    year SMALLINT NOT NULL,
    week_of_year SMALLINT NOT NULL

);

-- =====================================================
-- TABLE 5: DIM_CHANNEL
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_channel (

    -- Warehouse-generated primary key
    channel_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Banking transaction channel
    channel_name VARCHAR(50) NOT NULL UNIQUE

);

-- =====================================================
-- TABLE 6: DIM_TRANSACTION_TYPE
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_transaction_type (

    -- Warehouse-generated primary key
    transaction_type_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Type of banking transaction
    transaction_type VARCHAR(30) NOT NULL UNIQUE

);

-- =====================================================
-- TABLE 7: DIM_TRANSACTION_STATUS
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_transaction_status (

    -- Warehouse-generated primary key
    transaction_status_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Status of banking transaction
    transaction_status VARCHAR(30) NOT NULL UNIQUE

);

