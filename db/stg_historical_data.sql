DROP TABLE IF EXISTS stg_historical_data;
    CREATE TABLE stg_historical_data AS 
    SELECT  *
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
        PARTITION BY id, extracted_at
        ORDER BY extracted_at DESC
        ) AS rn
    FROM crypto_data
    ) t
    WHERE rn = 1;
