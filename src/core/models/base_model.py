from datetime import datetime
from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.ext.declarative import declared_attr
from ..database.config import Base

class BaseModel(Base):
    """Base model class that all other models will inherit from"""
    
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Automatically generate table name from class name
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower() + 's'

    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.id})>" 