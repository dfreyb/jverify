from sqlalchemy import Column, String, Date, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    id_number = Column(String(20), unique=True, nullable=False)
    surname = Column(String(100))
    firstname = Column(String(100))
    date_of_birth = Column(Date, nullable=True)
    nationality = Column(String(50))
    gender = Column(String(10))
    contract_number = Column(String(50))
    tax_number = Column(String(20), nullable=True)
    customer_type = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
