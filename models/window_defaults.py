from sqlalchemy import Column, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from src.core.database.config import Base

class WindowDefaults(Base):
    __tablename__ = "window_defaults"

    id = Column(Integer, primary_key=True, index=True)
    measure_sheet_id = Column(Integer, ForeignKey("measure_sheets.measure_sheet_id"), unique=True)

    same_frame_color = Column(Boolean, default=None)
    same_vendor = Column(Boolean, default=None)
    same_glass_color = Column(Boolean, default=None)

    # Relationship to MeasureSheet
    measure_sheet = relationship("MeasureSheet", back_populates="window_defaults")

    def __repr__(self):
        return f"<WindowDefaults(id={self.id}, measure_sheet_id={self.measure_sheet_id})>" 