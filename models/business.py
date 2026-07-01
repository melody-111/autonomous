from pydantic import BaseModel, Field
from typing import Optional

class BusinessLead(BaseModel):
    name: str = Field(..., description="Name of the business")
    category: str = Field(..., description="Category of the business")
    city: str = Field(..., description="City of the business")
    address: Optional[str] = Field(None, description="Full address")
    phone_number: Optional[str] = Field(None, description="Contact phone number")
    email: Optional[str] = Field(None, description="Publicly available email")
    website: Optional[str] = Field(None, description="Website URL")
    
    website_status: str = Field("Not Available", description="Status code or description (e.g., 200, 404, Broken, Not Available)")
    google_business_status: str = Field("Unknown", description="Status on Google Maps (e.g., Claimed, Unclaimed)")
    
    instagram: Optional[str] = Field(None, description="Instagram profile URL")
    facebook: Optional[str] = Field(None, description="Facebook profile URL")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")
    
    ratings: Optional[float] = Field(None, description="Average rating")
    reviews: Optional[int] = Field(None, description="Total review count")
    
    service_gap: str = Field("", description="Identified service gaps (e.g., Website Required, Social Media Needed)")
    source: str = Field(..., description="Source of the data (e.g., Google Maps, DuckDuckGo)")

    def to_dict(self):
        return self.model_dump()
