from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer_customer_type import CustomerCustomerType


class CustomerType(Base):
    __tablename__ = 'CustomerTypes'

    CustomerTypeID = Column(Integer, primary_key=True)
    CustomerTypeName = Column(String)
    CustomerTypeDescription = Column(String)

    # Back-reference to linking table
    customers = relationship("CustomerCustomerType", back_populates="customer_type")
