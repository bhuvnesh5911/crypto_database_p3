SELECT DISTINCT extracted_at
FROM fact_market_snapshot
ORDER BY extracted_at DESC;

WITH batch_times AS (
    SELECT DISTINCT extracted_at
    FROM fact_market_snapshot
    ORDER BY extracted_at DESC
    LIMIT 2
),
latest AS (
    SELECT *
    FROM fact_market_snapshot
    WHERE extracted_at = (SELECT MAX(extracted_at) FROM batch_times)
),
previous AS (
    SELECT *
    FROM fact_market_snapshot
    WHERE extracted_at = (SELECT MIN(extracted_at) FROM batch_times)
)
SELECT *
FROM latest l
LEFT JOIN previous p
ON l.id = p.id;


SELECT * FROM batch_metadata;