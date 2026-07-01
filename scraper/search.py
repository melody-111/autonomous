import requests
from bs4 import BeautifulSoup
from typing import List
from utils.logger import get_logger
from app.constants import DEFAULT_USER_AGENT
from models.business import BusinessLead
import time

logger = get_logger(__name__)

class BusinessSearcher:
    """Searches for businesses based on city and category."""
    
    def __init__(self, headless: bool = True):
        self.headless = headless # Unused in this lightweight version
        
    def search(self, city: str, category: str, max_count: int) -> List[BusinessLead]:
        """
        Perform a search query and return a list of initial BusinessLead objects.
        Uses DuckDuckGo Lite for reliable scraping without headless browsers.
        """
        query = f"{category} in {city}"
        logger.info(f"Starting search for: '{query}'")
        
        leads = []
        headers = {"User-Agent": DEFAULT_USER_AGENT}
        data = {"q": query}
        
        try:
            url = "https://lite.duckduckgo.com/lite/"
            logger.debug(f"Navigating to {url}")
            
            response = requests.post(url, headers=headers, data=data, timeout=15)
            response.raise_for_status()
            
            leads = self._parse_search_results(response.text, city, category, max_count)
            
        except Exception as e:
            logger.error(f"Error during search: {e}")
            
        logger.info(f"Found {len(leads)} potential leads from search.")
        return leads

    def _parse_search_results(self, html: str, city: str, category: str, max_count: int) -> List[BusinessLead]:
        leads = []
        soup = BeautifulSoup(html, "html.parser")
        
        # DuckDuckGo Lite uses tables for results
        results = soup.find_all("tr")
        for row in results:
            if len(leads) >= max_count:
                break
                
            title_a = row.find("a", class_="result-snippet") or row.find("a")
            
            # To get actual URL from DDG Lite, it's usually in a specific span or href
            # DDG lite often has the direct link in the next row or same row.
            if title_a and title_a.get("href"):
                name = title_a.text.strip()
                website = title_a.get('href', '')
                
                if website.startswith('/'):
                    continue
                
                # Basic filtering to avoid directories
                if any(directory in website.lower() for directory in ['yelp.com', 'justdial.com', 'facebook.com', 'indiamart.com', 'sulekha.com', 'practo.com', 'lybrate.com', 'google.com', 'duckduckgo.com', 'threebestrated']):
                    continue
                    
                # Prevent duplicates in the same pass
                if any(l.website == website for l in leads):
                    continue
                    
                lead = BusinessLead(
                    name=name,
                    category=category,
                    city=city,
                    website=website,
                    source="DuckDuckGo Search"
                )
                leads.append(lead)
                logger.debug(f"Found potential lead: {name} - {website}")
                
        return leads
