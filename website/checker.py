import requests
from utils.logger import get_logger
from app.config import settings
from app.constants import DEFAULT_USER_AGENT

logger = get_logger(__name__)

class WebsiteChecker:
    """Checks the status of a website."""
    
    @staticmethod
    def check_status(url: str) -> str:
        """Returns the status of the website (e.g., '200', '404', 'Broken', 'Not Available')."""
        if not url:
            return "Not Available"
            
        try:
            headers = {"User-Agent": DEFAULT_USER_AGENT}
            response = requests.get(url, headers=headers, timeout=settings.DEFAULT_TIMEOUT_MS / 1000)
            status_code = response.status_code
            if status_code == 200:
                return "200"
            elif status_code == 404:
                return "404"
            elif status_code >= 500:
                return "500"
            else:
                return str(status_code)
        except requests.RequestException as e:
            logger.debug(f"Website {url} check failed: {e}")
            return "Broken"
