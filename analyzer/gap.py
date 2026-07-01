from models.business import BusinessLead
from app.constants import (
    GAP_WEBSITE_REQUIRED,
    GAP_WEBSITE_BROKEN,
    GAP_SOCIAL_MEDIA_NEEDED,
    GAP_FACEBOOK_NEEDED,
    GAP_LINKEDIN_NEEDED
)

class GapAnalyzer:
    """Analyzes business data to identify service gaps."""
    
    @staticmethod
    def analyze(lead: BusinessLead) -> BusinessLead:
        gaps = []
        
        # Website Rules
        if not lead.website:
            gaps.append(GAP_WEBSITE_REQUIRED)
        elif lead.website_status in ["404", "500", "Broken", "Not Available"]:
            gaps.append(GAP_WEBSITE_BROKEN)
            
        # Social Media Rules
        if lead.website and lead.website_status == "200":
            if not lead.instagram:
                gaps.append(GAP_SOCIAL_MEDIA_NEEDED)
            if not lead.facebook:
                gaps.append(GAP_FACEBOOK_NEEDED)
            if not lead.linkedin:
                gaps.append(GAP_LINKEDIN_NEEDED)
                
        lead.service_gap = ", ".join(gaps)
        return lead
