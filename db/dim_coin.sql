DROP TABLE IF EXISTS dim_coin;
CREATE TABLE dim_coin (
    id TEXT PRIMARY KEY,
    symbol TEXT NOT NULL,
    name TEXT NOT NULL,
    first_seen TIMESTAMP NOT NULL,
    last_seen TIMESTAMP NOT NULL

);

INSERT INTO dim_coin (id, symbol, name, first_seen, last_seen)
SELECT
id,
symbol,
name,
MIN(extracted_at) AS first_seen,
MAX(extracted_at) AS last_seen
FROM stg_historical_data
GROUP BY id, symbol, name
