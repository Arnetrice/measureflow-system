from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from src.core.database.config import Base

class DoorDefaults(Base):
    __tablename__ = "door_defaults"

    id = Column(Integer, primary_key=True, index=True)
    measure_sheet_id = Column(Integer, ForeignKey("measure_sheets.measure_sheet_id"), unique=True)

    # Door-specific default fields
    same_frame_color = Column(Boolean, default=None)
    same_vendor = Column(Boolean, default=None)
    same_door_type = Column(Boolean, default=None)
    same_hinge_side = Column(Boolean, default=None)
    same_threshold_type = Column(Boolean, default=None)
    same_weather_stripping = Column(Boolean, default=None)

    # Relationship to MeasureSheet
    measure_sheet = relationship("MeasureSheet", back_populates="door_defaults")

    def __repr__(self):
        return f"<DoorDefaults(id={self.id}, measure_sheet_id={self.measure_sheet_id})>" 