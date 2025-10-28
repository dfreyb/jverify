import uuid
from sqlalchemy import Column, String, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.dialects.postgresql import UUID

class KRAResult(Base):
    __tablename__ = "kra_results"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False)
    kra_pin = Column(String(20))
    kra_name = Column(String(255))
    valid = Column(Boolean, default=False)
    raw_response = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())