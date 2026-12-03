
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 10: LOAD BRANCH DIMENSION
-- =====================================================

INSERT INTO warehouse.dim_branch (
    branch_id,
    branch_code,
    branch_name,
    county,
    city,
    opened_date,
    branch_status,
    effective_start_date,
    effective_end_date,
    is_current
)

SELECT
    branch_id,
    branch_code,
    branch_name,
    county,
    city,
    opened_date,
    branch_status,
    opened_date AS effective_start_date,
    NULL AS effective_end_date,
    TRUE AS is_current

FROM source.branches;
