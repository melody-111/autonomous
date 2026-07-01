import requests
from typing import Optional
from utils.logger import get_logger
from app.config import settings
from app.constants import DEFAULT_USER_AGENT

logger = get_logger(__name__)

class HTMLParser:
    """Basic HTML fetcher using requests as a fallback."""
    
    @staticmethod
    def fetch_html(url: str) -> Optional[str]:
        """Fetches HTML using requests."""
        try:
            headers = {"User-Agent": DEFAULT_USER_AGENT}
            response = requests.get(url, headers=headers, timeout=settings.DEFAULT_TIMEOUT_MS / 1000)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.debug(f"Failed to fetch HTML for {url}: {e}")
            return None
