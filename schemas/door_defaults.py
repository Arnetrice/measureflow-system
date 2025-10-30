from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DoorDefaultsBase(BaseModel):
    """Base schema for door defaults"""
    same_frame_color: Optional[bool] = None
    same_vendor: Optional[bool] = None
    same_door_type: Optional[bool] = None
    same_hinge_side: Optional[bool] = None
    same_threshold_type: Optional[bool] = None
    same_weather_stripping: Optional[bool] = None

class DoorDefaultsCreate(DoorDefaultsBase):
    """Schema for creating door defaults"""
    measure_sheet_id: int

class DoorDefaultsUpdate(DoorDefaultsBase):
    """Schema for updating door defaults"""
    pass

class DoorDefaultsOut(DoorDefaultsBase):
    """Schema for door defaults response"""
    id: int
    measure_sheet_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # For Pydantic v2 compatibility

class DoorDefaultsWithCustomer(DoorDefaultsOut):
    """Schema for door defaults with customer information"""
    customer_name: Optional[str] = None
    measure_sheet_status: Optional[str] = None
    is_deleted: Optional[bool] = None 