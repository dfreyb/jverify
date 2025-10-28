import uuid
from sqlalchemy import Column, String, Boolean, Date, Integer, ForeignKey, DateTime, JSON
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.dialects.postgresql import UUID

class IPRSResult(Base):
    __tablename__ = "iprs_results"


    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    customer_id = Column(String, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    iprs_full_name = Column(String(255))
    iprs_id_number = Column(String(20))
    iprs_dob = Column(Date)
    iprs_gender = Column(String(10))
    valid = Column(Boolean, default=False)
    match_score = Column(Integer)
    raw_response = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())