from models.business import BusinessLead
from typing import List
from utils.helper import extract_domain

class DataValidator:
    """Validates and cleans extracted business data."""
    
    @staticmethod
    def remove_duplicates(leads: List[BusinessLead]) -> List[BusinessLead]:
        """Removes duplicate leads based on website domain or name."""
        seen_domains = set()
        seen_names = set()
        unique_leads = []
        
        for lead in leads:
            is_duplicate = False
            
            # Check domain duplication
            if lead.website:
                domain = extract_domain(lead.website)
                if domain:
                    if domain in seen_domains:
                        is_duplicate = True
                    else:
                        seen_domains.add(domain)
            
            # Check name duplication (if no website or as secondary check)
            if not is_duplicate and lead.name:
                name_lower = lead.name.lower().strip()
                if name_lower in seen_names:
                    is_duplicate = True
                else:
                    seen_names.add(name_lower)
                    
            if not is_duplicate:
                unique_leads.append(lead)
                
        return unique_leads
