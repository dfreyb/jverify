import uuid
from sqlalchemy import Column, Boolean, String, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.dialects.postgresql import UUID

class LexisNexisResult(Base):
    __tablename__ = "lexisnexis_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False)
    match_found = Column(Boolean, default=False)
    risk_level = Column(String(50))
    valid = Column(Boolean, default=False)
    raw_response = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())