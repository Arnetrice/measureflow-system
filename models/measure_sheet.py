from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from src.core.database.config import Base

class MeasureSheet(Base):
    __tablename__ = "measure_sheets"

    measure_sheet_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id"), nullable=False)
    status = Column(String(50), default="initial")
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(100), default="Unknown")
    
    # Project specifications
    glass_type = Column(String(100))
    frame_color = Column(String(100))
    glass_color = Column(String(100))
    frame_type = Column(String(100))
    lift_scaffold = Column(Boolean)
    pool_screen = Column(Boolean)
    roof_access = Column(String(100))
    finance = Column(Boolean)
    
    # Conditional filtering toggles
    contains_windows = Column(Boolean, default=True)
    contains_doors = Column(Boolean, default=True)
    
    # Final notes for final measure sheet
    final_notes = Column(Text)
    
    # Final measure status tracking
    final_measure_status = Column(String(50), default="Not Started")

    # Relationships
    window_defaults = relationship("WindowDefaults", back_populates="measure_sheet", uselist=False)
    door_defaults = relationship("DoorDefaults", back_populates="measure_sheet", uselist=False)
    status_history = relationship("MeasureSheetStatusHistory", back_populates="measure_sheet")

    def __repr__(self):
        return f"<MeasureSheet(id={self.measure_sheet_id}, status={self.status})>" 