from typing import Any, Dict, Optional
import pandas as pd
import sys
import os
from sqlalchemy.orm import Session

# Add the parent directory to the Python path to import aux
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)
from utils.aux_functions import log_event

def normalize_asset_payload_to_dataframe(payload: Dict[str, Any], db_session: Optional[Session] = None) -> pd.DataFrame:
	"""
	Normalize the raw JSON payload returned by get_assets_data from CoinCap API v3 into a pandas DataFrame.
	
	Expected input shape (from /v3/assets/{asset_id}):
	{
	  "timestamp": <int>,
	  "data": { ... asset fields ... }
	}
	
	This function flattens the "data" object and maps it to the database schema fields.
	"""
	log_event(db_session, "process", "Starting data transformation", {"payload_keys": list(payload.keys())})
	
	if not isinstance(payload, dict) or "data" not in payload:
		error_msg = "Invalid payload: expected a dict with a 'data' key"
		log_event(db_session, "error", error_msg, {"payload_type": type(payload).__name__})
		frame = pd.DataFrame()
		return frame

	data_section = payload["data"]
	if not isinstance(data_section, dict):
		error_msg = "Invalid payload: 'data' must be an object"
		log_event(db_session, "error", error_msg, {"data_type": type(data_section).__name__})
		frame = pd.DataFrame()
		return frame

	# Extract timestamp from payload
	timestamp_value = payload.get("timestamp")
	if timestamp_value is None:
		log_event(db_session, "error", "Missing timestamp in payload")
		frame = pd.DataFrame()
		return frame

	# Create a new record with the mapped fields
	record = {
		"timestamp": timestamp_value,
		"asset_id": data_section.get("id", ""),
		"rank": data_section.get("rank", ""),
		"symbol": data_section.get("symbol", ""),
		"name": data_section.get("name", ""),
		"supply": data_section.get("supply", "0"),
		"max_supply": data_section.get("maxSupply", "0"),
		"market_cap_usd": data_section.get("marketCapUsd", "0"),
		"volume_usd_24hr": data_section.get("volumeUsd24Hr", "0"),
		"price_usd": data_section.get("priceUsd", "0"),
		"change_percent_24hr": data_section.get("changePercent24Hr", "0"),
		"vwap_24hr": data_section.get("vwap24Hr", "0"),
		"explorer": data_section.get("explorer", ""),
		"tokens": data_section.get("tokens", {})
	}

	log_event(db_session, "process", "Data section mapped to schema fields", {
		"data_keys": list(data_section.keys()),
		"mapped_fields": list(record.keys())
	})

	# Convert to DataFrame
	frame = pd.DataFrame([record])
	
	log_event(db_session, "process", "Data transformation completed", {
		"final_rows": len(frame),
		"final_columns": list(frame.columns),
		"asset_id": record.get("asset_id"),
		"symbol": record.get("symbol")
	})

	return frame


