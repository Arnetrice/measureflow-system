from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base

class SiteAddress(Base):
    __tablename__ = 'site_addresses'

    SiteAddressID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID'))
    ClientID = Column(Integer, ForeignKey('clients.ClientID'))
    OrderID = Column(Integer)

    SiteName = Column(String)
    AddressLine1 = Column(String)
    AddressLine2 = Column(String)
    City = Column(String)
    State = Column(String)
    PostalCode = Column(String)
    Country = Column(String)
    Notes = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)

