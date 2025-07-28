from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.client import Client

class ClientAddress(Base):
    __tablename__ = 'client_addresses'

    ClientAddressID = Column(Integer, primary_key=True)
    ClientID = Column(Integer, ForeignKey('clients.ClientID'))
    AddressType = Column(String)
    AddressLine1 = Column(String)
    AddressLine2 = Column(String)
    City = Column(String)
    State = Column(String)
    PostalCode = Column(String)
    Country = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)

    #Relatopnship back to Client
    client = relationship("Client", back_populates="addresses")
    