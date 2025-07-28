from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.client import Client

class ClientCustomer(Base):
    __tablename__ = 'client_customers'

    ClientCustomerID = Column(Integer, primary_key=True)
    ClientID = Column(Integer, ForeignKey('clients.ClientID'))
    CustomerName = Column(String)
    PhoneNumner = Column(String)
    Email = Column(String)
    CreatedAt = Column(DateTime)

    # Relationship back to Client
    client = relationship("Client", back_populates="client_customers")