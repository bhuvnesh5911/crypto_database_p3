DROP TABLE IF EXISTS fact_market_snapshot;
CREATE TABLE fact_market_snapshot (
    id TEXT NOT NULL,
    current_price NUMERIC,
    market_cap BIGINT,
    total_volume BIGINT,
    price_change_percentage_24h NUMERIC,
    extracted_at TIMESTAMP NOT NULL,

    CONSTRAINT fk_coin
    FOREIGN KEY (id)
    REFERENCES dim_coin(id),

    CONSTRAINT unique_coin_batch
        UNIQUE (id, extracted_at)
);

INSERT INTO fact_market_snapshot (
    id,
    current_price,
    market_cap,
    total_volume,
    price_change_percentage_24h,
    extracted_at
)
SELECT
id,
current_price,
market_cap,
total_volume,
price_change_percentage_24h,
extracted_at
FROM stg_historical_data;