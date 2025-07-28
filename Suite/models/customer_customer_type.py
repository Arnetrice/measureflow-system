from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from models.base import Base
# from models.customer import Customer
# from models.customer_type import CustomerType

class CustomerCustomerType(Base):
    __tablename__ = 'Customer_CustomerTypes'

    CustomerCustomerTypeID = Column(Integer, primary_key=True)
    CustomerID = Column(Integer, ForeignKey('customers.CustomerID')) 
    CustomerTypeID = Column(Integer, ForeignKey('CustomerTypes.CustomerTypeID'))

    # Relationships
    customer = relationship("Customer", back_populates="customer_types")
    customer_type = relationship("CustomerType", back_populates="customers")
