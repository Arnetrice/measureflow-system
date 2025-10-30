from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class WindowDefaultsBase(BaseModel):
    """Base schema for window defaults"""
    same_frame_color: Optional[bool] = None
    same_vendor: Optional[bool] = None
    same_glass_color: Optional[bool] = None

class WindowDefaultsCreate(WindowDefaultsBase):
    """Schema for creating window defaults"""
    measure_sheet_id: int

class WindowDefaultsUpdate(WindowDefaultsBase):
    """Schema for updating window defaults"""
    pass

class WindowDefaultsOut(WindowDefaultsBase):
    """Schema for window defaults response"""
    id: int
    measure_sheet_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # For Pydantic v2 compatibility

class WindowDefaultsWithCustomer(WindowDefaultsOut):
    """Schema for window defaults with customer information"""
    customer_name: Optional[str] = None
    measure_sheet_status: Optional[str] = None 