from models.base import Base
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from models.customer_contact import CustomerContact
from models.customer_address import CustomerAddress
from models.customer_note import CustomerNote
from models.customer_external_note import CustomerExternalNote
from models.customer_contact_history import CustomerContactHistory
from models.client import Client
from models.customer_customer_type import CustomerCustomerType
from models.site_address import SiteAddress

# from models.customer_contact import CustomerContact
# from models.customer_address import CustomerAddress
# from models.customer_note import CustomerNote
# from models.customer_external_note import CustomerExternalNote
# from models.customer_contact_history import CustomerContactHistory
# from models.client import Client
# from models.customer_customer_type import CustomerCustomerType
# from models.site_address import SiteAddress

class Customer(Base):
    __tablename__ = "customers"

    CustomerID = Column(Integer, primary_key=True)
    CustomerName = Column(String)
    CustomerPrimaryPhoneNumber = Column(String)
    CustomerPrimaryEmail = Column(String)
    CreatedAt = Column(DateTime)
    UpdatedAt = Column(DateTime)

    #Relationships
    contacts = relationship("CustomerContact", back_populates="customer")
    addresses = relationship("CustomerAddress", back_populates="customer")
    notes = relationship("CustomerNote", back_populates="customer")
    external_notes = relationship("CustomerExternalNote", back_populates="customer")
    contact_history = relationship("CustomerContactHistory", back_populates="customer")
    customer_types = relationship("CustomerCustomerType", back_populates="customer")
    clients = relationship("Client", back_populates="customer")
    site_addresses = relationship("SiteAddress", back_populates="customer")