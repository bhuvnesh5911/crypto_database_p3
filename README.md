# Crypto Market Data Pipeline

## 📌 Overview

This project implements a production-style Data Engineering pipeline that ingests cryptocurrency market data from an external API and builds a layered warehouse model with auditing and data quality controls.

The goal of this project is to demonstrate:

- API ingestion
- Pagination handling (offset, page, cursor)
- Retry logic & rate limiting
- Raw → Staging → Warehouse layering
- Fact & Dimension modeling
- Snapshot-based change detection
- Batch metadata tracking
- Data quality validation
- Idempotent loading

---

## 🏗 Architecture

The pipeline follows a layered architecture:

Raw Layer  
→ Staging Layer  
→ Warehouse Layer  
→ Analytics Layer  
→ Metadata & Data Quality Layer  

---

## 🔹 Raw Layer

- Stores data exactly as received from API.
- Append-only structure.
- Used for reprocessing and audit.

Table:
- `crypto_data`

---

## 🔹 Staging Layer

- Cleans and deduplicates data.
- Enforces consistent schema.
- Removes structural inconsistencies.

Tables:
- `stg_historical_clean`
- `stg_latest_snapshot`

---

## 🔹 Warehouse Layer

Implements dimensional modeling:

Dimension Table:
- `dim_coin`

Fact Table:
- `fact_market_snapshot`

Summary Table:
- `daily_market_summary`

Derived Table:
- `coin_change_summary`

---

## 🔹 Metadata Layer

Tracks batch executions and pipeline state.

Table:
- `batch_metadata`

Columns:
- batch_id
- extracted_at
- total_rows_loaded
- status (SUCCESS / FAILED / EMPTY)
- notes

---

## 🔹 Data Quality Layer

Ensures data correctness before analytics usage.

Table:
- `data_quality_log`

Checks include:
- Duplicate detection
- Null checks
- Negative value checks

---

## 🚀 Features

- Offset-based pagination
- Page-based pagination
- Cursor-based pagination
- Retry logic with exponential backoff
- Timeout handling
- Loop safety guards
- Schema validation
- Change detection (latest vs previous batch)
- Idempotent database inserts
- Batch execution tracking

---

## 🛠 Tech Stack

- Python
- Requests
- psycopg2
- SQLAlchemy
- PostgreSQL
- Pandera
- Logging

---

## ▶ How to Run

1. Configure `.env` file with DB credentials.
2. Run:

```bash
python main.py