
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 8: LOAD CUSTOMER DIMENSION
-- =====================================================

INSERT INTO warehouse.dim_customer (
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    gender,
    date_of_birth,
    registration_date,
    county,
    city,
    customer_status,
    effective_start_date,
    effective_end_date,
    is_current
)

SELECT
    customer_id,
    first_name,
    last_name,
    email,
    phone,
    gender,
    date_of_birth,
    registration_date,
    county,
    city,
    customer_status,
    registration_date AS effective_start_date,
    NULL AS effective_end_date,
    TRUE AS is_current

FROM source.customers;
