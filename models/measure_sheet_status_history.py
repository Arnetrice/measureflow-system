from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from src.core.database.config import Base

class MeasureSheetStatusHistory(Base):
    __tablename__ = "measure_sheet_status_history"

    id = Column(Integer, primary_key=True, index=True)
    measure_sheet_id = Column(Integer, ForeignKey("measure_sheets.measure_sheet_id"), nullable=False)
    status_type = Column(Enum('initial', 'final', name='status_type_enum'), nullable=False)
    old_status = Column(String(50))
    new_status = Column(String(50), nullable=False)
    changed_by = Column(String(100), nullable=False)
    changed_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text)

    # Relationships
    measure_sheet = relationship("MeasureSheet", back_populates="status_history")

    def __repr__(self):
        return f"<MeasureSheetStatusHistory(id={self.id}, measure_sheet_id={self.measure_sheet_id}, status_type={self.status_type}, old_status={self.old_status}, new_status={self.new_status})>"


