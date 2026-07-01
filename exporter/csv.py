import pandas as pd
import os
from typing import List
from models.business import BusinessLead
from app.config import settings
from app.constants import EXCEL_COLUMNS
from utils.logger import get_logger

logger = get_logger(__name__)

class CSVExporter:
    """Exports business leads to a CSV file (Fallback)."""
    
    @staticmethod
    def export(leads: List[BusinessLead], filename: str = "output.csv") -> str:
        if not leads:
            return ""
            
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(settings.OUTPUT_DIR, filename)
        
        data = [lead.to_dict() for lead in leads]
        # For CSV, just dump the dict keys
        df = pd.DataFrame(data)
        
        try:
            df.to_csv(filepath, index=False)
            logger.info(f"Successfully exported to CSV: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return ""
