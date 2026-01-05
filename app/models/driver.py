"""
Driver model for database
"""
from sqlalchemy import Column, String, DateTime, Boolean, Text, Numeric, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class Driver(Base):
    __tablename__ = "drivers"
    
    driver_id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    name = Column(Text, nullable=False)
    phone_number = Column(Text, nullable=False)
    email = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True)
    kyc_verified = Column(Boolean, default=False)
    primary_location = Column(Text)
    profile_url = Column(Text)
    wallet_balance = Column(Numeric(10, 2), default=0.00)
    licence_number = Column(Text)
    aadhar_number = Column(Text)
    licence_url = Column(Text)
    aadhar_url = Column(Text)
    licence_expiry = Column(Date)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")