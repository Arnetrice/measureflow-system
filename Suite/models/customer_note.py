from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Boolean, String
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer import Customer

class CustomerNote(Base):
    __tablename__ = 'customer_notes'

    NoteID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    NoteDate = Column(DateTime)
    Notetext = Column(Text)
    Createdby = Column(String)
    IsPinned = Column(Boolean)

    # Relationship back to Customer
    customer = relationship("Customer", back_populates="notes")