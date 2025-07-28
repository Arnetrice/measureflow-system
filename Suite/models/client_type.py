from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from models.base import Base
# from models.client_client_type import ClientClientType


class ClientType(Base):
    __tablename__ = 'client_types'

    ClientTypeID = Column(Integer, primary_key=True)
    ClientTypeName = Column(String)
    ClientTypeDescription = Column(String)

    # Back reference to linking table
    clients = relationship("ClientClientType", back_populates="client")