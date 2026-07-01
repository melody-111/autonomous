from models.business import BusinessLead
from bs4 import BeautifulSoup
import re
from utils.logger import get_logger

logger = get_logger(__name__)

class BusinessListingParser:
    """Extracts business details from a listing or homepage HTML."""
    
    @staticmethod
    def extract_details_from_html(html: str, lead: BusinessLead) -> BusinessLead:
        """
        Attempts to extract Phone and Address from generic HTML.
        In a real Maps scraper, this would target specific CSS classes.
        """
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator=' ', strip=True)
        
        # 1. Phone Extraction (Basic regex for common formats)
        if not lead.phone_number:
            phone_pattern = re.compile(r'(\+?\d{1,3}[-.\s]??\(?\d{2,4}\)?[-.\s]??\d{3,4}[-.\s]??\d{3,4})')
            phones = phone_pattern.findall(text)
            for p in phones:
                cleaned = re.sub(r'[^\d+]', '', p)
                if 8 <= len(cleaned) <= 15: # Validish phone length
                    lead.phone_number = p.strip()
                    logger.debug(f"Extracted phone: {lead.phone_number}")
                    break
                    
        # 2. Ratings / Reviews (Mocking or attempting schema extraction)
        # Without a specific directory (like Google Maps), getting accurate ratings is tough.
        # We will look for Schema.org LocalBusiness json-ld.
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            try:
                import json
                data = json.loads(script.string)
                if isinstance(data, dict):
                    if data.get('@type') in ['LocalBusiness', 'Dentist', 'MedicalClinic', 'Organization']:
                        # Try to get address
                        if not lead.address and 'address' in data:
                            addr = data['address']
                            if isinstance(addr, dict):
                                lead.address = f"{addr.get('streetAddress', '')}, {addr.get('addressLocality', '')}".strip(', ')
                        # Try to get rating
                        if not lead.ratings and 'aggregateRating' in data:
                            rating = data['aggregateRating']
                            if isinstance(rating, dict):
                                lead.ratings = float(rating.get('ratingValue', 0))
                                lead.reviews = int(rating.get('reviewCount', 0))
            except Exception:
                continue
                
        return lead
