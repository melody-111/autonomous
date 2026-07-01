from bs4 import BeautifulSoup
from models.business import BusinessLead
import re

class SocialMediaExtractor:
    """Extracts social media links from HTML."""
    
    @staticmethod
    def extract(html: str, lead: BusinessLead) -> BusinessLead:
        if not html:
            return lead
            
        soup = BeautifulSoup(html, "html.parser")
        links = soup.find_all("a", href=True)
        
        for link in links:
            href = link['href'].lower()
            
            # Instagram
            if not lead.instagram and ('instagram.com' in href) and not any(x in href for x in ['share', 'intent']):
                lead.instagram = link['href']
                
            # Facebook
            if not lead.facebook and ('facebook.com' in href or 'fb.com' in href) and not any(x in href for x in ['sharer', 'share']):
                lead.facebook = link['href']
                
            # LinkedIn
            if not lead.linkedin and ('linkedin.com/company' in href or 'linkedin.com/in' in href) and not any(x in href for x in ['shareArticle']):
                lead.linkedin = link['href']
                
        return lead
