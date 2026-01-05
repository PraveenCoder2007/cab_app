"""
Trip Driver Request model for database
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class TripDriverRequest(Base):
    __tablename__ = "trip_driver_requests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    trip_id = Column(UUID(as_uuid=True), ForeignKey("trips.id"), nullable=False)
    driver_id = Column(UUID(as_uuid=True), ForeignKey("drivers.driver_id"), nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    response_message = Column(Text)
    requested_at = Column(DateTime, server_default="now()")
    responded_at = Column(DateTime)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")