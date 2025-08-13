from typing import Any, Dict, Optional
import requests
import sys
import os
from sqlalchemy.orm import Session

# Add the parent directory to the Python path to import aux
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)
from utils.aux_functions import log_event


def create_coincap_session(base_url: str, token: Optional[str] = None, timeout: Optional[float] = 60.0) -> requests.Session | None:
	"""
	Create a configured HTTP session for the CoinCap API.

	Requires the API base URL. Optionally accepts a bearer token and default timeout.
	"""

	print(base_url)
	try:
		session = requests.Session()
		session.headers.update({
			"Accept": "application/json",
		})
		if token:
			session.headers.update({"Authorization": f"Bearer {token}"})
		# Store settings on the session for convenience
		session.base_url = base_url.rstrip("/")
		session.request_timeout = timeout
		return session
	except Exception as e:
		log_event(None, "error", f"Failed to create CoinCap session: {str(e)}", {"error_type": type(e).__name__})
		return None


def get_assets_data(
	session: requests.Session,
	asset_id: str,
	db_session: Optional[Session] = None
) -> Dict[str, Any]:
	"""
	Fetch a single asset from /v3/assets/{asset_id} and return the raw JSON payload.
	"""

	if session is None:
		log_event(db_session, "error", "Session is None. Use create_coincap_session to initialize it.")
		return None

	base_url: str = getattr(session, "base_url", "").rstrip("/")  # type: ignore[assignment]
	if not base_url:
		log_event(db_session, "error", "Session is missing base_url. Use create_coincap_session to initialize it.")
		return None

	url = f"{base_url}/v3/assets/{asset_id}"
	
	log_event(db_session, "api", f"Fetching asset data", {"asset_id": asset_id, "url": url})
	
	try:
		resp = session.get(url, timeout=getattr(session, "request_timeout", None))
		resp.raise_for_status()
		
		log_event(db_session, "api", f"Asset data fetched successfully", {
			"asset_id": asset_id, 
			"status_code": resp.status_code,
			"response_size": len(resp.content)
		})
		
		return resp.json()
		
	except requests.exceptions.RequestException as e:
		log_event(db_session, "error", f"Failed to fetch asset data", {
			"asset_id": asset_id,
			"url": url,
			"error": str(e)
		})
		return None


