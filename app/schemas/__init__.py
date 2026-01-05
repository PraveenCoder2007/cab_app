"""
Pydantic schemas for API request/response models
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel

# Driver schemas
class DriverBase(BaseModel):
    name: str
    phone_number: str
    email: str
    is_active: bool
    kyc_verified: bool
    primary_location: Optional[str] = None
    profile_url: Optional[str] = None
    wallet_balance: Optional[Decimal] = None
    licence_number: Optional[str] = None
    aadhar_number: Optional[str] = None
    licence_url: Optional[str] = None
    aadhar_url: Optional[str] = None
    licence_expiry: Optional[datetime] = None

class Driver(DriverBase):
    driver_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Vehicle schemas
class VehicleBase(BaseModel):
    license_plate: str
    make: str
    model: str
    year: str
    color: str
    vehicle_type: str
    is_active: bool

class Vehicle(VehicleBase):
    id: UUID
    driver_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Trip schemas
class TripBase(BaseModel):
    passenger_name: str
    passenger_phone: str
    pickup_location: str
    dropoff_location: str
    pickup_latitude: Optional[Decimal] = None
    pickup_longitude: Optional[Decimal] = None
    dropoff_latitude: Optional[Decimal] = None
    dropoff_longitude: Optional[Decimal] = None
    distance_km: Optional[Decimal] = None
    duration_minutes: Optional[Decimal] = None
    fare_amount: Decimal
    status: str

class Trip(TripBase):
    id: UUID
    vehicle_id: UUID
    tariff_id: UUID
    requested_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Trip Driver Request schemas
class TripDriverRequestBase(BaseModel):
    status: str
    response_message: Optional[str] = None

class TripDriverRequest(TripDriverRequestBase):
    id: UUID
    trip_id: UUID
    driver_id: UUID
    requested_at: datetime
    responded_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Payment schemas
class PaymentTransactionBase(BaseModel):
    amount: Decimal
    payment_method: str
    transaction_reference: Optional[str] = None
    status: str
    payment_gateway_response: Optional[str] = None

class PaymentTransaction(PaymentTransactionBase):
    id: UUID
    trip_id: UUID
    driver_id: UUID
    processed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Wallet schemas
class WalletTransactionBase(BaseModel):
    transaction_type: str
    amount: Decimal
    balance_after: Decimal
    description: Optional[str] = None
    reference_id: Optional[str] = None

class WalletTransaction(WalletTransactionBase):
    id: UUID
    driver_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class WalletBalance(BaseModel):
    driver_id: UUID
    balance: Decimal

# Tariff schemas
class VehicleTariffConfigBase(BaseModel):
    vehicle_type: str
    base_fare: Decimal
    per_km_rate: Decimal
    per_minute_rate: Decimal
    minimum_fare: Decimal
    surge_multiplier: Decimal
    is_active: bool
    description: Optional[str] = None

class VehicleTariffConfig(VehicleTariffConfigBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True