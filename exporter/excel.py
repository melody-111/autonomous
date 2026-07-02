import pandas as pd
import os
from typing import List
from models.business import BusinessLead
from app.config import settings
from app.constants import EXCEL_COLUMNS
from utils.logger import get_logger
from openpyxl.utils import get_column_letter

logger = get_logger(__name__)

class ExcelExporter:
    """Exports business leads to an automatically formatted Excel file."""
    
    @staticmethod
    def export(leads: List[BusinessLead], filename: str = settings.DEFAULT_FILENAME) -> str:
        if not leads:
            logger.warning("No leads to export.")
            return ""
            
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(settings.OUTPUT_DIR, filename)
        
        # Convert leads to list of dicts mapped to columns
        data = []
        for lead in leads:
            # Website Status
            web_status = "No"
            if lead.website:
                if lead.website_status in ["404", "500", "Broken", "Not Available"]:
                    web_status = "Broken"
                else:
                    web_status = "Has"
                    
            # GMB Status
            gmb_status = "Not Listed"
            if lead.source == "Google Maps":
                if lead.phone_number and lead.address:
                    gmb_status = "Listed & Complete"
                else:
                    gmb_status = "Incomplete"
                    
            # Social Media Status
            insta_status = "Active" if lead.instagram else "Not Present"
            fb_status = "Active" if lead.facebook else "Not Present"
            
            row = {
                "Business Name": lead.name,
                "Category": lead.category,
                "City/Area": lead.city,
                "Phone Number": lead.phone_number,
                "Email": lead.email,
                "Website URL": lead.website,
                "Website Status": web_status,
                "GMB Status": gmb_status,
                "Instagram URL": lead.instagram,
                "Instagram Status": insta_status,
                "Facebook URL": lead.facebook,
                "Facebook Status": fb_status,
                "LinkedIn URL": lead.linkedin,
                "Ratings": lead.ratings,
                "Reviews": lead.reviews,
                "Visible Service Gaps": lead.service_gap,
                "Source": lead.source
            }
            data.append(row)
            
        df = pd.DataFrame(data, columns=EXCEL_COLUMNS)
        
        try:
            # Write to Excel with Pandas
            writer = pd.ExcelWriter(filepath, engine='openpyxl')
            df.to_excel(writer, index=False, sheet_name='Leads')
            
            worksheet = writer.sheets['Leads']
            
            from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
            from openpyxl.worksheet.hyperlink import Hyperlink
            
            # Styles
            header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
            header_font = Font(color="FFFFFF", bold=True)
            border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
            link_font = Font(color="0563C1", underline="single")
            
            # Format Headers
            for cell in worksheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.border = border
                cell.alignment = Alignment(horizontal="center", vertical="center")
                
            worksheet.freeze_panes = "A2"
            
            # Auto-adjust column widths and apply cell styles
            for i, col in enumerate(df.columns):
                col_letter = get_column_letter(i + 1)
                max_length = len(col)
                
                for row_idx, cell in enumerate(worksheet[col_letter], 1):
                    if row_idx > 1: # Skip header
                        cell.border = border
                        cell.alignment = Alignment(vertical="center")
                        val = cell.value
                        if val:
                            val_str = str(val)
                            max_length = max(max_length, len(val_str))
                            
                            # Add hyperlink formatting for URL columns
                            if col in ["Website", "Instagram", "Facebook", "LinkedIn"] and val_str.startswith("http"):
                                cell.hyperlink = val_str
                                cell.font = link_font
                                cell.value = "Link" if len(val_str) > 30 else val_str
                
                # Cap column width at 40
                adjusted_width = min(max_length + 2, 40)
                worksheet.column_dimensions[col_letter].width = adjusted_width
                
            writer.close()
            logger.info(f"Successfully exported {len(leads)} leads to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {e}")
            return ""
