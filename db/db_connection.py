from sqlalchemy import create_engine, insert, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.engine import Engine
from typing import Any, Dict, List, Union
import sys
import os

# Get the directory where etl.py is located
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from utils.aux_functions import log_event


def create_postgresql_session(database_url: str) -> Session | None:
	"""
	Create and return a SQLAlchemy Session bound to a PostgreSQL engine.

	Requires a database URL and ensures the psycopg (v3) driver is used.
	"""
	# Extract host and port from URL for logging (without sensitive info)
	from urllib.parse import urlparse
	parsed_url = urlparse(database_url)
	host = parsed_url.hostname
	port = parsed_url.port
	database = parsed_url.path.lstrip('/')
	
	log_event(None, "db", "Creating PostgreSQL session", {"host": host, "port": port, "database": database})
	
	try:
		url = database_url
		engine = create_engine(url, pool_pre_ping=True)
		SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
		session = SessionLocal()
		
		# Test the connection
		session.connection().execute(text("SELECT 1"))
		session.commit()
		log_event(session, "db", "PostgreSQL session created and tested successfully", {"host": host, "port": port, "database": database})
		
		return session
		
	except Exception as e:
		log_event(None, "error", "Failed to create PostgreSQL session", {
			"host": host, 
			"port": port, 
			"database": database,
			"error": str(e)
		})
		return None


def run_sql_script(session: Session, sql_script: str) -> None:
	"""
	Execute a raw SQL script (possibly containing multiple statements) on the
	Session's connection. Supports per-session settings (e.g., SET app.db_admin_password).
	Suitable for running schema files like db/schema.sql.
	"""

	log_event(session, "db", "Executing SQL script", {
		"script_length": len(sql_script),
	})
	
	try:
		print(f"sql script: {sql_script}")
		raw_connection = session.connection
		raw_connection.cursor().execute(sql_script)
		session.commit()	
		log_event(session, "db", "SQL script executed successfully")
		
	except Exception as e:
		session.rollback()
		log_event(session, "error", "Failed to execute SQL script", {"error": str(e)})
		raise


def run_sql_file(session: Session, file_path: str, encoding: str = "utf-8") -> None:
	"""
	Read a SQL file from disk and execute it via run_sql_script.
	"""
	log_event(session, "db", "Reading SQL file", {"file_path": file_path, "encoding": encoding})
	
	try:
		with open(file_path, "r", encoding=encoding) as f:
			sql_script = f.read()
		
		log_event(session, "db", "SQL file read successfully", {"file_path": file_path, "file_size": len(sql_script)})
		run_sql_script(session, sql_script)
		
	except FileNotFoundError as e:
		log_event(session, "error", "SQL file not found", {"file_path": file_path, "error": str(e)})
		raise
	except Exception as e:
		log_event(session, "error", "Failed to read SQL file", {"file_path": file_path, "error": str(e)})
		raise


def insert_data(session: Session, table_name: str, data: Union[Dict[str, Any], List[Dict[str, Any]]]) -> int:
	"""
	Generic function to insert data into a PostgreSQL table.
	
	Parameters:
	- session: active SQLAlchemy Session bound to a PostgreSQL engine
	- table_name: name of the destination table
	- data: single record as dict or list of records as list of dicts
	
	Returns the number of rows inserted.
	"""
	engine = session.get_bind()
	engine.dispose()
	if engine is None:
		error_msg = "Session is not bound to an engine"
		log_event(session, "error", error_msg)
		raise RuntimeError(error_msg)
	
	from sqlalchemy import MetaData, Table
	metadata = MetaData()
	table = Table(table_name, metadata, autoload_with=engine)
	
	# Handle single record vs list of records
	if isinstance(data, dict):
		records = [data]
		row_count = 1
	else:
		records = data
		row_count = len(records)
	
	if not records:
		log_event(session, "db", f"No data to insert into {table_name}")
		return 0
	
	log_event(session, "db", f"Inserting data into {table_name}", {
		"table_name": table_name,
		"records_count": row_count,
		"table_columns": [col.name for col in table.columns]
	})
	
	try:
		# Execute insert
		session.connection().execute(insert(table), records)
		session.commit()
		log_event(session, "db", f"Data inserted successfully into {table_name}", {
			"table_name": table_name,
			"rows_inserted": row_count
		})
		
		return row_count
		
	except Exception as e:
		session.rollback()
		log_event(session, "error", f"Failed to insert data into {table_name}", {
			"table_name": table_name,
			"error": str(e),
			"records_count": row_count
		})
		return 0
