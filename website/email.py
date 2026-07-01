from bs4 import BeautifulSoup
from models.business import BusinessLead
import re

class EmailExtractor:
    """Extracts email addresses from HTML."""
    
    @staticmethod
    def extract(html: str, lead: BusinessLead) -> BusinessLead:
        if not html or lead.email:
            return lead
            
        # Try finding mailto: links first (more reliable)
        soup = BeautifulSoup(html, "html.parser")
        mailto_links = soup.select('a[href^="mailto:"]')
        
        if mailto_links:
            href = mailto_links[0].get('href', '')
            email = href.replace('mailto:', '').split('?')[0].strip()
            if '@' in email:
                lead.email = email
                return lead
                
        # Regex fallback on text
        text = soup.get_text(separator=' ')
        email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b')
        emails = email_pattern.findall(text)
        
        # Filter out common false positives (like example.com or image assets)
        valid_emails = [e for e in emails if not e.endswith(('.png', '.jpg', '.jpeg', '.gif', 'example.com'))]
        
        if valid_emails:
            lead.email = valid_emails[0]
            
        return lead
