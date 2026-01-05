"""
Trip model for database
"""
from sqlalchemy import Column, String, DateTime, Numeric, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base

class Trip(Base):
    __tablename__ = "trips"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id"), nullable=False)
    tariff_id = Column(UUID(as_uuid=True), ForeignKey("vehicle_tariff_config.id"), nullable=False)
    passenger_name = Column(String(255), nullable=False)
    passenger_phone = Column(String(20), nullable=False)
    pickup_location = Column(Text, nullable=False)
    dropoff_location = Column(Text, nullable=False)
    pickup_latitude = Column(Numeric(10, 8))
    pickup_longitude = Column(Numeric(11, 8))
    dropoff_latitude = Column(Numeric(10, 8))
    dropoff_longitude = Column(Numeric(11, 8))
    distance_km = Column(Numeric(8, 2))
    duration_minutes = Column(Numeric(8, 2))
    fare_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    requested_at = Column(DateTime, server_default="now()")
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="trips")
    tariff = relationship("VehicleTariffConfig", back_populates="trips")
    driver_requests = relationship("TripDriverRequest", back_populates="trip")
    payments = relationship("PaymentTransaction", back_populates="trip")