from db.engine import SessionLocal, engine
from models.base import Base
from models.customer import Customer
import models

# Create all tables
Base.metadata.create_all(bind=engine)

session = SessionLocal()
try:
    customer = session.query(Customer).first()
    print(customer.CustomerName if customer else "No customers found.")
finally:
    session.close()