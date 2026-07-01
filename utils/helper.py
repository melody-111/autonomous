import re
from urllib.parse import urlparse
from typing import Optional
from urllib.parse import urlparse

def clean_url(url: str) -> Optional[str]:
    """Cleans and validates a URL."""
    if not url:
        return None
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    try:
        result = urlparse(url)
        if all([result.scheme, result.netloc]):
            return url
    except Exception:
        pass
    return None

def clean_phone(phone: str) -> Optional[str]:
    """Basic phone number cleaning."""
    if not phone:
        return None
    # Remove non-numeric characters except +
    cleaned = re.sub(r'[^\d+]', '', phone)
    return cleaned if cleaned else None

def extract_domain(url: str) -> Optional[str]:
    """Extracts the domain from a URL for deduplication/matching."""
    cleaned = clean_url(url)
    if cleaned:
        parsed = urlparse(cleaned)
        netloc = parsed.netloc
        if netloc.startswith("www."):
            netloc = netloc[4:]
        return netloc
    return None
