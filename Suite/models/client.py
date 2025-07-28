from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.client_address import ClientAddress
# from models.client_client_type import ClientClientType
# from models.client_customer import ClientCustomer
# from site_address import SiteAddress

class Client(Base):
    __tablename__ = 'clients'

    ClientID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    ClientName = Column(String)
    PhoneNumber = Column(String)
    Email = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)

    # Relationship back to customer
    customer = relationship("customer", back_populates="clients")

    # Relationships to other client-linked tables
    addresses = relationship("ClientAddress", back_populates="client")
    client_types = relationship("ClientClientType", back_populates="client")
    client_customers = relationship("ClientCustomer", back_populates="client")
    site_addresses = relationship("SiteAddress", back_populates="client:)")