CREATE TYPE pipeline_status AS ENUM (
    'SUCCESS',
    'FAILED',
    'EMPTY'
);

CREATE TABLE batch_metadata (
    batch_id SERIAL PRIMARY KEY,
    extracted_at TIMESTAMP NOT NULL,
    total_rows_loaded INT,
    status pipeline_status NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);