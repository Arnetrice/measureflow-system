from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer import Customer
# from models.customer_contact import CustomerContact

class CustomerContactHistory(Base):
    __tablename__ = 'customer_contact_history'

    ContactHistoryID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    ContactID = Column(Integer, ForeignKey('customer_contacts.ContactID'))
    ContactDate = Column(DateTime)
    Method = Column(String)
    Summary = Column(String)
    Notes = Column(Text)
    CreatedBy = Column(String)

    # Relationship back to Customer
    customer = relationship("Customer", back_populates="contact_history")
    contact = relationship("CustomerContact", back_populates="contact_history")