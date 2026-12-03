
-- =====================================================
-- FINCORE BANK DATA WAREHOUSE
-- STEP 6: POPULATE DATE DIMENSION
-- =====================================================

WITH calendar AS (
    SELECT
        generated_date::DATE AS full_date
    FROM GENERATE_SERIES(
        DATE '2015-09-10',
        DATE '2026-11-29',
        INTERVAL '1 day'
    ) AS series(generated_date)
)

INSERT INTO warehouse.dim_date (
    date_key,
    full_date,
    day,
    day_name,
    month,
    month_name,
    quarter,
    year,
    week_of_year
)

SELECT
    TO_CHAR(full_date, 'YYYYMMDD')::INTEGER AS date_key,
    full_date,
    EXTRACT(DAY FROM full_date)::SMALLINT,
    TO_CHAR(full_date, 'FMDay'),
    EXTRACT(MONTH FROM full_date)::SMALLINT,
    TO_CHAR(full_date, 'FMMonth'),
    EXTRACT(QUARTER FROM full_date)::SMALLINT,
    EXTRACT(YEAR FROM full_date)::SMALLINT,
    EXTRACT(WEEK FROM full_date)::SMALLINT

FROM calendar

ON CONFLICT (date_key) DO NOTHING;
