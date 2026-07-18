DROP TABLE IF EXISTS daily_market_summary;

CREATE TABLE daily_market_summary (
    snapshot_date DATE PRIMARY KEY,
    total_market_cap BIGINT,
    avg_price_change NUMERIC,
    total_volume BIGINT,
    coin_count INT
);

INSERT INTO daily_market_summary (
    snapshot_date,
    total_market_cap,
    avg_price_change,
    total_volume,
    coin_count
)

SELECT
    DATE(extracted_at) AS snapshot_date,
    SUM(market_cap) AS total_market_cap,
    AVG(price_change_percentage_24h) AS avg_price_change,
    SUM(total_volume) AS total_volume,
    COUNT(DISTINCT id)
FROM fact_market_snapshot
GROUP BY DATE(extracted_at)


