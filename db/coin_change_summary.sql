DROP TABLE IF EXISTS coin_change_summary;

CREATE TABLE coin_change_summary (
    id TEXT,
    latest_batch TIMESTAMP,
    current_price NUMERIC,
    previous_price NUMERIC,
    price_diff NUMERIC,
    current_market_cap BIGINT,
    previous_market_cap BIGINT,
    market_cap_diff BIGINT,
    change_type TEXT
);

INSERT INTO coin_change_summary
WITH batch_time AS (
    SELECT DISTINCT extracted_at
    FROM fact_market_snapshot
    ORDER BY extracted_at DESC
    LIMIT 2
),
latest AS (
    SELECT *
    FROM fact_market_snapshot
    WHERE extracted_at = (SELECT MAX(extracted_at) FROM batch_time)
),
previous AS (
    SELECT *
    FROM fact_market_snapshot
    WHERE extracted_at = (SELECT MIN(extracted_at) FROM batch_time)
)
SELECT
    l.id,
    l.extracted_at AS latest_batch,
    l.current_price,
    p.current_price AS previous_price,
    (l.current_price - p.current_price) AS price_diff,
    l.market_cap,
    p.market_cap AS previous_market_cap,
    (l.market_cap - p.market_cap) AS market_cap_diff,
    CASE
        WHEN p.id IS NULL THEN 'NEW'
        WHEN l.current_price > p.current_price THEN 'INCREASE'
        WHEN l.current_price < p.current_price THEN 'DECREASE'
        ELSE 'NO_CHANGE'
    END AS change_type
FROM latest l
LEFT JOIN previous p
ON l.id = p.id;