import json
import logging
from typing import Any, Dict, Optional

from sqlalchemy import MetaData, Table, insert
from sqlalchemy.orm import Session
from datetime import datetime, timezone


def log_event(session: Session, log_type: str, message: str, details: Optional[Dict[str, Any]] = None) -> None:
	"""
	Insert a log record into the "logs" table and print it to the console.

	Parameters:
	- session: active SQLAlchemy Session bound to a PostgreSQL engine (can be None for console-only logging)
	- log_type: category of the log (e.g., "api", "db", "process", "error")
	- message: human-readable message
	- details: optional dictionary with structured metadata (stored as JSONB)
	"""
	# Console output via logging (always available)
	if details is None:
		logging.info("[%s] %s", log_type, message)
	else:
		logging.info("[%s] %s | details=%s", log_type, message, json.dumps(details, ensure_ascii=False))
	
	# Database logging (only if session is available)
	if session is not None:
		try:
			engine = session.get_bind()
			engine.dispose()
			metadata = MetaData()
			logs_table = Table("logs", metadata, autoload_with=engine)
			payload: Dict[str, Any] = {"log_time": datetime.now(timezone.utc), "log_type": log_type, "message": message}
			if details is not None:
				payload["details"] = details

			print(payload)

			session.connection().execute(insert(logs_table).values(payload))
			session.commit()
				
		except Exception as e:
			# If database logging fails, log the error to console but don't crash
			print(message)
			session.rollback()
			logging.error("[%s] Failed to log to database: %s", log_type, str(e))
			return
	else:
		# When session is None, only log to console (already done above)
		pass
		
	return


