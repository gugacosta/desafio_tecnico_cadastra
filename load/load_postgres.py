from typing import Any, Dict, List

import pandas as pd
import sys
import os
from sqlalchemy import MetaData, Table
from sqlalchemy.orm import Session

from transform.coincap_currency_transformation import normalize_asset_payload_to_dataframe
from db.db_connection import insert_data

# Add the parent directory to the Python path to import aux
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)
from utils.aux_functions import log_event



def insert_asset_payload_into_table(session: Session, table_name: str, frame: pd.DataFrame) -> int:
	"""
	Normalize a raw CoinCap asset payload and insert rows into the specified PostgreSQL table.

	- session: an active SQLAlchemy Session
	- table_name: name of the destination table
	- payload: raw JSON as returned by get_assets_dataframe

	Returns the number of rows attempted to insert.
	"""
	log_event(session, "db", f"Starting data insertion into {table_name}", {
		"table_name": table_name,
		"input_rows": len(frame),
		"input_columns": list(frame.columns)
	})
	engine = session.get_bind()
	engine.dispose()
	metadata = MetaData()
	table = Table(table_name, metadata, autoload_with=engine)

	# Intersect DataFrame columns with table columns to avoid inserting unknown fields
	valid_columns = [col.name for col in table.columns]
	columns_to_use: List[str] = [c for c in frame.columns if c in valid_columns]
	
	log_event(session, "db", f"Column validation for {table_name}", {
		"valid_table_columns": valid_columns,
		"dataframe_columns": list(frame.columns),
		"columns_to_use": columns_to_use
	})
	
	if not columns_to_use:
		error_msg = "No matching columns between DataFrame and destination table"
		log_event(session, "error", error_msg, {
			"table_name": table_name,
			"valid_columns": valid_columns,
			"frame_columns": list(frame.columns)
		})
		raise ValueError(error_msg)

	records: List[Dict[str, Any]] = frame[columns_to_use].to_dict(orient="records")
	if not records:
		log_event(session, "db", f"No records to insert into {table_name}")
		return 0

	log_event(session, "db", f"Preparing to insert {len(records)} records into {table_name}")
	
	# Use the wrapper function instead of direct insert
	rows_inserted = insert_data(session, table_name, records)
	
	log_event(session, "db", f"Data insertion completed for {table_name}", {
		"table_name": table_name,
		"rows_inserted": rows_inserted,
		"expected_rows": len(records)
	})
	
	return rows_inserted


