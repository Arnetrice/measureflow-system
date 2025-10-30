from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MeasureSheetBase(BaseModel):
    """Base schema for measure sheets"""
    customer_id: int
    status: Optional[str] = "initial"
    created_by: Optional[str] = "Unknown"
    
    # Project specifications
    glass_type: Optional[str] = None
    frame_color: Optional[str] = None
    glass_color: Optional[str] = None
    frame_type: Optional[str] = None
    lift_scaffold: Optional[bool] = None
    pool_screen: Optional[bool] = None
    roof_access: Optional[str] = None
    finance: Optional[bool] = None
    
    # Conditional filtering toggles
    contains_windows: Optional[bool] = True
    contains_doors: Optional[bool] = True

class MeasureSheetCreate(MeasureSheetBase):
    """Schema for creating measure sheets"""
    pass

class MeasureSheetUpdate(MeasureSheetBase):
    """Schema for updating measure sheets"""
    pass

class MeasureSheetOut(MeasureSheetBase):
    """Schema for measure sheet response"""
    measure_sheet_id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # For Pydantic v2 compatibility 