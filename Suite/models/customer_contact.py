from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer import Customer
# from models.customer_contact_history import CustomerContactHistory

class CustomerContact(Base):
    __tablename__ = 'customer_contacts'

    ContactID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    ContactName = Column(String)
    ContactPhoneNumber = Column(String)
    ContactEmail = Column(String)
    ContactRole = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)

    # Relationship back to Customer
    customer = relationship("Customer", back_populates="contacts")
    contact_history = relationship("CustomerContactHistory", back_populates="contact")