from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer import Customer

class CustomerExternalNote(Base):
    __tablename__ = 'customer_external_notes'

    ExternalNoteID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    Source = Column(String)
    SubmittedAt = Column(DateTime)
    SubmittedBy = Column(String)
    NoteText = Column(Text)

    # Relationship back to Customer
    customer = relationship("Customer", back_populates="external_notes")