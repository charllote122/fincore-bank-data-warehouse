CREATE TABLE IF NOT EXISTS warehouse.etl_checkpoint (
    pipeline_name VARCHAR(100) PRIMARY KEY,
    last_processed_id BIGINT NOT NULL DEFAULT 0,
    last_successful_run TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);