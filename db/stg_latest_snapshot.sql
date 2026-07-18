DROP TABLE IF EXISTS stg_latest_snapshot;
CREATE TABLE stg_latest_snapshot AS 
SELECT * 
FROM (
    SELECT
    id,
    symbol,
    name,
    current_price,
    market_cap,
    total_volume,
    price_change_percentage_24h,
    extracted_at,
    ROW_NUMBER() OVER (
        PARTITION BY id 
        ORDER BY extracted_at DESC
    ) AS rn
    FROM stg_historical_data
)
WHERE rn = 1;
