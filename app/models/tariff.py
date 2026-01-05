"""
Vehicle Tariff Configuration model for database
"""
from sqlalchemy import Column, String, DateTime, Numeric, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class VehicleTariffConfig(Base):
    __tablename__ = "vehicle_tariff_config"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    vehicle_type = Column(String(50), nullable=False)
    base_fare = Column(Numeric(10, 2), nullable=False)
    per_km_rate = Column(Numeric(10, 2), nullable=False)
    per_minute_rate = Column(Numeric(10, 2), nullable=False)
    minimum_fare = Column(Numeric(10, 2), nullable=False)
    surge_multiplier = Column(Numeric(4, 2), default=1.0)
    is_active = Column(Boolean, default=True)
    description = Column(Text)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")
    
    # Relationships
    trips = relationship("Trip", back_populates="tariff")