import os
import sys
import time
import logging

# Add current directory to Python path for aux import
sys.path.insert(0, '.')

from db.db_connection import create_postgresql_session, run_sql_file
from extract.coincap_data import create_coincap_session, get_assets_data
from transform.coincap_currency_transformation import normalize_asset_payload_to_dataframe
from load.load_postgres import insert_asset_payload_into_table
from utils.aux_functions import log_event

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

## Config
database_user=os.getenv("DB_USER", "")
database_name=os.getenv("DB_NAME", "")
database_host=os.getenv("DB_HOST", "")
database_password=os.getenv("DB_PASSWORD", "")
database_port=int(os.getenv("DB_PORT", "5432"))
coincap_api_url=os.getenv("COINCAP_API_URL", "https://rest.coincap.io")
coincap_token=os.getenv("COINCAP_TOKEN")
mode=os.getenv("MODE", "running")


def run_etl(mode: str):
    # Postgres connection
    database_url = f"postgresql://{database_user}:{database_password}@{database_host}:{database_port}/{database_name}"
    postgres_session = create_postgresql_session(database_url)

    if mode == "initialize" and postgres_session is not None:
        log_event(None, "info", "Running ETL in initialize mode")
        run_sql_file(postgres_session, "db/schema.sql")
        return None

    # Extract data from coincap
    coincap_api_session = create_coincap_session(coincap_api_url, coincap_token)
    if coincap_api_session is not None:
        bitcoin_data= get_assets_data(coincap_api_session, "bitcoin")
        ethereum_data = get_assets_data(coincap_api_session, "ethereum")
        print(bitcoin_data)
        print(ethereum_data)

    ## Transform data from coincap
    if bitcoin_data is not None:
        bitcoin_data_df = normalize_asset_payload_to_dataframe(bitcoin_data)
        print(bitcoin_data_df)
    if ethereum_data is not None:
        ethereum_data_df = normalize_asset_payload_to_dataframe(ethereum_data)
        print(ethereum_data_df)

    # Load data into postgres
    if bitcoin_data_df is not None and postgres_session is not None:
        insert_asset_payload_into_table(postgres_session, "bitcoin_history", bitcoin_data_df)
    if ethereum_data_df is not None:
        insert_asset_payload_into_table(postgres_session, "ethereum_history", ethereum_data_df)

    return None


if __name__ == "__main__":
    if mode == "initialize":
        run_etl(mode)
    else:
        refresh_interval = 60
        while True:
            run_etl(mode)
            log_event(None, "info", "Waiting to new pooling")
            time.sleep(refresh_interval)




