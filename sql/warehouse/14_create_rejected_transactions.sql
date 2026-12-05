CREATE TABLE IF NOT EXISTS staging.rejected_transactions (
    rejection_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    transaction_id BIGINT,

    transaction_reference VARCHAR(100),

    rejection_reason TEXT NOT NULL,

    rejected_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    pipeline_name VARCHAR(100) NOT NULL
        DEFAULT 'bank_transactions_pipeline'
);