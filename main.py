import requests
import pandas as pd
import pandera.pandas as pa
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from datetime import datetime 
from datetime import timedelta
import json
import psycopg2
import logging

load_dotenv() # used to load .env & access

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s - %(message)s]",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("main.log"),
        logging.StreamHandler()
    ]
)

url = "https://api.coingecko.com/api/v3/coins/markets"
LOG_FILE = "pipeline.log"
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
full_log_path = os.path.join(LOG_DIR, LOG_FILE)


API_KEY = os.getenv("COINGECKO_API_KEY")
DB_PASS = os.getenv("DB_USER")
DB_USER = os.getenv("DB_PASS")
DB_PORT = os.getenv("DB_PORT")
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")


my_params = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 20,
    "page": 1
}



raw_folder = os.path.join("data_lake", "1_raw")
os.makedirs(raw_folder, exist_ok=True)

#----------- logging() ----------
# def write_log(level, message):

#     now  = datetime.now().strftime('%Y-%m-%d %H-%M-%S')

#     with open(full_log_path, "a", encoding="utf-8") as file:
#         file.write(f"[{now}] [{level}] [{message}]\n")
#     print(f"[{level}] [{message}]")

#--------- fetch() -------------

def fetch_data():
    logging.info(" START API REQUESTS")
    
    try:
        response = requests.get(url, params=my_params)
        response.raise_for_status()
        data = response.json()

        logging.info("SUCCESSFULLY API FETCH INTO JSON")

        with open(os.path.join(raw_folder, "crypto_raw_YYYYMMDD.json"), "w") as json_file:
            json.dump(data, json_file)

        logging.info(f"FETCHED {len(data)} RECORDS")
        return data
    
    except Exception as e:
        logging.error(f"FAILED TO FETCH: {e}")
        return None

#--------- validation() ---------------
    
def transform_data(raw_data):
    logging.info( "STARTING TRANSFORMATION")

    df = pd.json_normalize(raw_data)
    df["extracted_at"] = datetime.now()
    

    REQUIRED_COLUMNS = {"id", "symbol", "name" "current_price", "market_cap", "total_volume", "price_change_percentage_24h", "extracted_at"}

    api_schema = pa.DataFrameSchema( # the main continer blueprint for final , flat pd DataFrame look lik 
        columns={                 # A dict for column definition       
            "id": pa.Column(pa.String, nullable=False),
            "symbol": pa.Column(pa.String, nullable=False),
            "name": pa.Column(pa.String, nullable=False),
            "current_price": pa.Column(pa.Float, nullable=False),
            "market_cap": pa.Column(pa.Int64, nullable=False),
            "total_volume": pa.Column(pa.Int64, nullable=False),
            "price_change_percentage_24h": pa.Column(
                pa.Float64,
                nullable=True
            ),
            "extracted_at": pa.Column(
                pa.DateTime,
                nullable=False

            )
        },
    coerce =True
    )
    
    

    try:

        validate_df = api_schema.validate(df, lazy=True)

        logging.info("CLEAN DF LOADING")

        return validate_df
    
    except pa.errors.SchemaError  as err:
        logging.error(f"FAILED: {err}")
        return None 


# ---------- load() -----------------

def load_data(df):
    logging.info("CONNECTING TO DATABASE")

    DB_PASS = os.getenv("DB_PASS")
    DB_USER = os.getenv("DB_USER")
    DB_PORT = os.getenv("DB_PORT")
    DB_HOST = os.getenv("DB_HOST")
    DB_NAME = os.getenv("DB_NAME")

    batch_time = datetime.now()
    row_inserted = 0
    status = "FAILED"
    notes = ""

    conn = None

    try:
        engine = create_engine(f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}")

        table_name = "crypto_data"
        df["extracted_at"] = batch_time

        df.to_sql(
            table_name,
            engine,
            if_exists="append",
            index=False
        )

        conn = psycopg2.connect(
        host = DB_HOST,
        database = DB_NAME,
        user = DB_USER,
        port = DB_PORT,
        password = DB_PASS
       )
       
        curr = conn.cursor()

        curr.execute("""
            SELECT COUNT(*)
            FROM crypto_data
            WHERE extracted_at = %s
         """, (batch_time,)
        )

        row_inserted = curr.fetchone()[0]

        if row_inserted == 0:
            status = "EMPTY"
            notes = "No rows Loaded"
        else:
            status = "SUCCESS"
            notes = f"rows inserted {row_inserted}"


        logging.info(f"DATA LOADED SUCCESSFULLY {row_inserted}")

        curr.close()

    except Exception as e:
        row_inserted = 0
        status = "FAILED"
        notes = str(e)
        logging.error(f"DATABASE LOADED FAIL: {e}")

    finally:
        if conn:
            conn.close( )

    insert_metadata(batch_time, row_inserted, status, notes)

    return row_inserted


def insert_metadata(batch_time,row_inserted, status, notes):
   
    DB_PASS = os.getenv("DB_PASS")
    DB_USER = os.getenv("DB_USER")
    DB_PORT = os.getenv("DB_PORT")
    DB_HOST = os.getenv("DB_HOST")
    DB_NAME = os.getenv("DB_NAME")

    conn = psycopg2.connect(
        host = DB_HOST,
        database = DB_NAME,
        user = DB_USER,
        port = DB_PORT,
        password = DB_PASS
    )

    curr = conn.cursor()

    query = """
        INSERT INTO batch_metadata (
        extracted_at,
        total_rows_loaded,
        status,
        notes
        )
        VALUES (%s, %s, %s, %s)
       """
    
    curr.execute(query, (batch_time, row_inserted, status, notes))

    conn.commit()

    curr.close()
    conn.close()

    logging.info(f"metadata inserted with {status}")



# -------- main pipeline -------

def main():
    logging.info("PIPELINE STARTED")    
        
    raw_data = fetch_data()
    
    if raw_data:
        df = transform_data(raw_data)

        if df is not None:
            load_data(df)
    logging.info("PIPELINE FINISHED \n")

if __name__ == "__main__":
    main()





