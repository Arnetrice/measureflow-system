from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.client import Client
# from models.client_type import ClientType

class ClientClientType(Base):
    __tablename__ = 'client_client_types'

    ClientClientTypeID = Column(Integer, primary_key=True)
    ClientID = Column(Integer, ForeignKey('clients.ClientID'))
    ClientIDType = Column(Integer, ForeignKey('client_types.ClientTypeID'))

    # Relationships\# Import ClientClientType here to avoid circular imports
    client = relationship("Client", back_populates="client_types")
    client_type = relationship("ClientType", back_populates="clients")