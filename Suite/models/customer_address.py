from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer import Customer

class CustomerAddress(Base):
    __tablename__ = 'customer_addresses'

    CustomerAddressID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    AddressType = Column(String)
    AddressLine1 = Column(String)
    AddressLine2 = Column(String)
    City = Column(String)
    State = Column(String)
    PostalCode = Column(String)
    Country = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)

    # Relationship back to customer
    customer = relationship("Customer", back_populates="addresses")