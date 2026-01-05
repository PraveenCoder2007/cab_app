"""  
Complete Cab App API with all CRUD operations for Admin Portal
Includes GET, POST, PUT, DELETE operations for cab booking management
"""
from typing import List, Optional
from datetime import datetime, date
from decimal import Decimal
from uuid import UUID
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel
from sqlalchemy import text
from app.database import engine

router = APIRouter()

# PYDANTIC MODELS FOR REQUESTS
class DriverCreate(BaseModel):
    name: str
    phone_number: str
    email: Optional[str] = None
    licence_number: Optional[str] = None
    aadhar_number: Optional[str] = None
    primary_location: Optional[str] = None
    licence_expiry: Optional[date] = None

class DriverUpdate(BaseModel):
    name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None
    kyc_verified: Optional[bool] = None
    primary_location: Optional[str] = None
    licence_number: Optional[str] = None
    aadhar_number: Optional[str] = None
    licence_expiry: Optional[date] = None

class VehicleCreate(BaseModel):
    driver_id: str
    license_plate: str
    make: str
    model: str
    year: str
    color: str
    vehicle_type: str

class VehicleUpdate(BaseModel):
    license_plate: Optional[str] = None
    make: Optional[str] = None
    model: Optional[str] = None
    year: Optional[str] = None
    color: Optional[str] = None
    vehicle_type: Optional[str] = None
    is_active: Optional[bool] = None

class TripCreate(BaseModel):
    driver_id: str
    vehicle_id: Optional[str] = None
    passenger_name: str
    passenger_phone: str
    pickup_location: str
    dropoff_location: str
    pickup_latitude: Optional[float] = None
    pickup_longitude: Optional[float] = None
    dropoff_latitude: Optional[float] = None
    dropoff_longitude: Optional[float] = None
    fare_amount: Decimal
    distance_km: Optional[Decimal] = None

class TripUpdate(BaseModel):
    status: Optional[str] = None
    fare_amount: Optional[Decimal] = None
    distance_km: Optional[Decimal] = None
    duration_minutes: Optional[int] = None

class WalletTransaction(BaseModel):
    driver_id: str
    transaction_type: str  # credit, debit
    amount: Decimal
    description: Optional[str] = None
    reference_id: Optional[str] = None

class TariffCreate(BaseModel):
    vehicle_type: str
    base_fare: Decimal
    per_km_rate: Decimal
    per_minute_rate: Decimal
    minimum_fare: Decimal
    surge_multiplier: Optional[Decimal] = 1.0
    description: Optional[str] = None

# DRIVERS ENDPOINTS - GET, POST, PUT, DELETE
@router.get("/drivers")
def get_all_drivers():
    """Get all drivers"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM drivers ORDER BY created_at DESC"))
            drivers = [dict(row._mapping) for row in result]
            return {"drivers": drivers, "count": len(drivers)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/drivers")
def create_driver(driver: DriverCreate):
    """Create new driver"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                INSERT INTO drivers (name, phone_number, email, licence_number, aadhar_number, 
                                   primary_location, licence_expiry, is_active, kyc_verified, wallet_balance)
                VALUES (:name, :phone, :email, :licence, :aadhar, :location, :expiry, true, false, 0.00)
                RETURNING driver_id
            """), {
                "name": driver.name,
                "phone": driver.phone_number,
                "email": driver.email,
                "licence": driver.licence_number,
                "aadhar": driver.aadhar_number,
                "location": driver.primary_location,
                "expiry": driver.licence_expiry
            })
            conn.commit()
            driver_id = result.fetchone()[0]
            return {"message": "Driver created successfully", "driver_id": str(driver_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/drivers/{driver_id}")
def update_driver(driver_id: str, driver: DriverUpdate):
    """Update driver information"""
    try:
        with engine.connect() as conn:
            # Build dynamic update query
            updates = []
            params = {"driver_id": driver_id}
            
            for field, value in driver.dict(exclude_unset=True).items():
                if value is not None:
                    updates.append(f"{field} = :{field}")
                    params[field] = value
            
            if not updates:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            updates.append("updated_at = now()")
            query = f"UPDATE drivers SET {', '.join(updates)} WHERE driver_id = :driver_id"
            
            result = conn.execute(text(query), params)
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            return {"message": "Driver updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/drivers/{driver_id}")
def delete_driver(driver_id: str):
    """Soft delete driver (set inactive)"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE drivers SET is_active = false, updated_at = now() 
                WHERE driver_id = :id
            """), {"id": driver_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            return {"message": "Driver deactivated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/drivers/{driver_id}/verify-kyc")
def verify_driver_kyc(driver_id: str):
    """Verify driver KYC"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE drivers SET kyc_verified = true, updated_at = now() 
                WHERE driver_id = :id
            """), {"id": driver_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            return {"message": "Driver KYC verified successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
def get_driver(driver_id: str):
    """Get driver by ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM drivers WHERE driver_id = :id"), {"id": driver_id})
            driver = result.fetchone()
            if not driver:
                raise HTTPException(status_code=404, detail="Driver not found")
            return {"driver": dict(driver._mapping)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/drivers/{driver_id}/profile")
def get_driver_profile(driver_id: str):
    """Get driver profile with wallet balance"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT driver_id, name, phone_number, email, is_active, kyc_verified,
                       primary_location, profile_url, wallet_balance, licence_expiry
                FROM drivers WHERE driver_id = :id
            """), {"id": driver_id})
            driver = result.fetchone()
            if not driver:
                raise HTTPException(status_code=404, detail="Driver not found")
            return {"profile": dict(driver._mapping)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# VEHICLES ENDPOINTS - GET, POST, PUT, DELETE
@router.get("/vehicles")
def get_all_vehicles():
    """Get all vehicles"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM vehicles ORDER BY created_at DESC"))
            vehicles = [dict(row._mapping) for row in result]
            return {"vehicles": vehicles, "count": len(vehicles)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/vehicles")
def create_vehicle(vehicle: VehicleCreate):
    """Create new vehicle"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                INSERT INTO vehicles (driver_id, license_plate, make, model, year, color, vehicle_type, is_active)
                VALUES (:driver_id, :plate, :make, :model, :year, :color, :type, true)
                RETURNING vehicle_id
            """), {
                "driver_id": vehicle.driver_id,
                "plate": vehicle.license_plate,
                "make": vehicle.make,
                "model": vehicle.model,
                "year": vehicle.year,
                "color": vehicle.color,
                "type": vehicle.vehicle_type
            })
            conn.commit()
            vehicle_id = result.fetchone()[0]
            return {"message": "Vehicle created successfully", "vehicle_id": str(vehicle_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/vehicles/{vehicle_id}")
def update_vehicle(vehicle_id: str, vehicle: VehicleUpdate):
    """Update vehicle information"""
    try:
        with engine.connect() as conn:
            updates = []
            params = {"vehicle_id": vehicle_id}
            
            for field, value in vehicle.dict(exclude_unset=True).items():
                if value is not None:
                    updates.append(f"{field} = :{field}")
                    params[field] = value
            
            if not updates:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            updates.append("updated_at = now()")
            query = f"UPDATE vehicles SET {', '.join(updates)} WHERE vehicle_id = :vehicle_id"
            
            result = conn.execute(text(query), params)
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Vehicle not found")
            
            return {"message": "Vehicle updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/vehicles/{vehicle_id}")
def delete_vehicle(vehicle_id: str):
    """Soft delete vehicle"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE vehicles SET is_active = false, updated_at = now() 
                WHERE vehicle_id = :id
            """), {"id": vehicle_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Vehicle not found")
            
            return {"message": "Vehicle deactivated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/vehicles/driver/{driver_id}")
def get_vehicles_by_driver(driver_id: str):
    """Get vehicles by driver ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM vehicles WHERE driver_id = :id"), {"id": driver_id})
            vehicles = [dict(row._mapping) for row in result]
            return {"vehicles": vehicles, "count": len(vehicles)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TRIPS ENDPOINTS
@router.get("/trips")
def get_all_trips(limit: int = Query(50, le=100)):
    """Get all trips with limit"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM trips ORDER BY created_at DESC LIMIT :limit"), {"limit": limit})
            trips = [dict(row._mapping) for row in result]
            return {"trips": trips, "count": len(trips)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trips/{trip_id}")
def get_trip(trip_id: str):
    """Get trip by ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM trips WHERE trip_id = :id"), {"id": trip_id})
            trip = result.fetchone()
            if not trip:
                raise HTTPException(status_code=404, detail="Trip not found")
            return {"trip": dict(trip._mapping)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trips/driver/{driver_id}")
def get_trips_by_driver(driver_id: str, status: Optional[str] = None):
    """Get trips by driver ID with optional status filter"""
    try:
        with engine.connect() as conn:
            if status:
                result = conn.execute(text("""
                    SELECT * FROM trips WHERE driver_id = :driver_id AND status = :status 
                    ORDER BY created_at DESC
                """), {"driver_id": driver_id, "status": status})
            else:
                result = conn.execute(text("""
                    SELECT * FROM trips WHERE driver_id = :driver_id ORDER BY created_at DESC
                """), {"driver_id": driver_id})
            trips = [dict(row._mapping) for row in result]
            return {"trips": trips, "count": len(trips)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trips/active")
def get_active_trips():
    """Get all active trips"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM trips WHERE status IN ('pending', 'accepted', 'in_progress') 
                ORDER BY created_at DESC
            """))
            trips = [dict(row._mapping) for row in result]
            return {"active_trips": trips, "count": len(trips)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# PAYMENTS ENDPOINTS
@router.get("/payments")
def get_all_payments():
    """Get all payment transactions"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM payment_transactions ORDER BY created_at DESC"))
            payments = [dict(row._mapping) for row in result]
            return {"payments": payments, "count": len(payments)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/payments/driver/{driver_id}")
def get_payments_by_driver(driver_id: str):
    """Get payment transactions by driver ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM payment_transactions WHERE driver_id = :id ORDER BY created_at DESC
            """), {"id": driver_id})
            payments = [dict(row._mapping) for row in result]
            return {"payments": payments, "count": len(payments)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/payments/trip/{trip_id}")
def get_payments_by_trip(trip_id: str):
    """Get payment transactions by trip ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM payment_transactions WHERE trip_id = :id ORDER BY created_at DESC
            """), {"id": trip_id})
            payments = [dict(row._mapping) for row in result]
            return {"payments": payments, "count": len(payments)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WALLET ENDPOINTS
@router.get("/wallet/driver/{driver_id}")
def get_wallet_transactions(driver_id: str):
    """Get wallet transactions by driver ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM wallet_transactions WHERE driver_id = :id ORDER BY created_at DESC
            """), {"id": driver_id})
            transactions = [dict(row._mapping) for row in result]
            return {"transactions": transactions, "count": len(transactions)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/wallet/driver/{driver_id}/balance")
def get_driver_wallet_balance(driver_id: str):
    """Get current wallet balance for driver"""
    try:
        with engine.connect() as conn:
            # Get balance from drivers table
            result = conn.execute(text("""
                SELECT wallet_balance FROM drivers WHERE driver_id = :id
            """), {"id": driver_id})
            driver = result.fetchone()
            if not driver:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            balance = float(driver.wallet_balance) if driver.wallet_balance else 0.0
            return {"driver_id": driver_id, "balance": balance}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TARIFFS ENDPOINTS
@router.get("/tariffs")
def get_all_tariffs():
    """Get all vehicle tariff configurations"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM vehicle_tariff_config ORDER BY created_at DESC"))
            tariffs = [dict(row._mapping) for row in result]
            return {"tariffs": tariffs, "count": len(tariffs)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tariffs/vehicle-type/{vehicle_type}")
def get_tariff_by_vehicle_type(vehicle_type: str):
    """Get tariff by vehicle type"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM vehicle_tariff_config WHERE vehicle_type = :type AND is_active = true
            """), {"type": vehicle_type})
            tariff = result.fetchone()
            if not tariff:
                raise HTTPException(status_code=404, detail="Tariff not found for vehicle type")
            return {"tariff": dict(tariff._mapping)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TRIP REQUESTS ENDPOINTS
@router.get("/trip-requests")
def get_all_trip_requests():
    """Get all trip driver requests"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM trip_driver_requests ORDER BY created_at DESC"))
            requests = [dict(row._mapping) for row in result]
            return {"trip_requests": requests, "count": len(requests)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trip-requests/trip/{trip_id}")
def get_trip_requests_by_trip(trip_id: str):
    """Get trip driver requests by trip ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM trip_driver_requests WHERE trip_id = :id ORDER BY created_at DESC
            """), {"id": trip_id})
            requests = [dict(row._mapping) for row in result]
            return {"trip_requests": requests, "count": len(requests)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trip-requests/driver/{driver_id}")
def get_trip_requests_by_driver(driver_id: str):
    """Get trip driver requests by driver ID"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT * FROM trip_driver_requests WHERE driver_id = :id ORDER BY created_at DESC
            """), {"id": driver_id})
            requests = [dict(row._mapping) for row in result]
            return {"trip_requests": requests, "count": len(requests)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ANALYTICS ENDPOINTS
@router.get("/analytics/driver/{driver_id}/summary")
def get_driver_analytics(driver_id: str):
    """Get driver analytics summary"""
    try:
        with engine.connect() as conn:
            # Get trip stats
            trip_stats = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_trips,
                    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_trips,
                    SUM(CASE WHEN status = 'completed' THEN fare_amount ELSE 0 END) as total_earnings
                FROM trips WHERE driver_id = :id
            """), {"id": driver_id}).fetchone()
            
            # Get wallet balance
            wallet = conn.execute(text("""
                SELECT wallet_balance FROM drivers WHERE driver_id = :id
            """), {"id": driver_id}).fetchone()
            
            return {
                "driver_id": driver_id,
                "total_trips": trip_stats.total_trips or 0,
                "completed_trips": trip_stats.completed_trips or 0,
                "total_earnings": float(trip_stats.total_earnings or 0),
                "wallet_balance": float(wallet.wallet_balance or 0) if wallet else 0
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/overview")
def get_system_overview():
    """Get system overview analytics"""
    try:
        with engine.connect() as conn:
            # Get counts
            drivers_count = conn.execute(text("SELECT COUNT(*) as count FROM drivers")).fetchone().count
            active_drivers = conn.execute(text("SELECT COUNT(*) as count FROM drivers WHERE is_active = true")).fetchone().count
            total_trips = conn.execute(text("SELECT COUNT(*) as count FROM trips")).fetchone().count
            active_trips = conn.execute(text("SELECT COUNT(*) as count FROM trips WHERE status IN ('pending', 'accepted', 'in_progress')")).fetchone().count
            
            return {
                "total_drivers": drivers_count,
                "active_drivers": active_drivers,
                "total_trips": total_trips,
                "active_trips": active_trips
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TRIP MANAGEMENT ENDPOINTS
@router.post("/trips")
def create_trip(trip: TripCreate):
    """Create new trip"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                INSERT INTO trips (driver_id, vehicle_id, passenger_name, passenger_phone, 
                                 pickup_location, dropoff_location, pickup_latitude, pickup_longitude,
                                 dropoff_latitude, dropoff_longitude, fare_amount, distance_km, status)
                VALUES (:driver_id, :vehicle_id, :passenger_name, :passenger_phone, 
                        :pickup_loc, :dropoff_loc, :pickup_lat, :pickup_lng,
                        :dropoff_lat, :dropoff_lng, :fare, :distance, 'pending')
                RETURNING trip_id
            """), {
                "driver_id": trip.driver_id,
                "vehicle_id": trip.vehicle_id,
                "passenger_name": trip.passenger_name,
                "passenger_phone": trip.passenger_phone,
                "pickup_loc": trip.pickup_location,
                "dropoff_loc": trip.dropoff_location,
                "pickup_lat": trip.pickup_latitude,
                "pickup_lng": trip.pickup_longitude,
                "dropoff_lat": trip.dropoff_latitude,
                "dropoff_lng": trip.dropoff_longitude,
                "fare": trip.fare_amount,
                "distance": trip.distance_km
            })
            conn.commit()
            trip_id = result.fetchone()[0]
            return {"message": "Trip created successfully", "trip_id": str(trip_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/trips/{trip_id}")
def update_trip(trip_id: str, trip: TripUpdate):
    """Update trip information"""
    try:
        with engine.connect() as conn:
            updates = []
            params = {"trip_id": trip_id}
            
            for field, value in trip.dict(exclude_unset=True).items():
                if value is not None:
                    updates.append(f"{field} = :{field}")
                    params[field] = value
            
            if not updates:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            updates.append("updated_at = now()")
            query = f"UPDATE trips SET {', '.join(updates)} WHERE trip_id = :trip_id"
            
            result = conn.execute(text(query), params)
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Trip not found")
            
            return {"message": "Trip updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trips/{trip_id}/complete")
def complete_trip(trip_id: str):
    """Mark trip as completed"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE trips SET status = 'completed', completed_at = now(), updated_at = now()
                WHERE trip_id = :id
            """), {"id": trip_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Trip not found")
            
            return {"message": "Trip completed successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trips/{trip_id}/cancel")
def cancel_trip(trip_id: str, reason: str = Body(..., embed=True)):
    """Cancel trip"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE trips SET status = 'cancelled', updated_at = now()
                WHERE trip_id = :id
            """), {"id": trip_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Trip not found")
            
            return {"message": "Trip cancelled successfully", "reason": reason}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WALLET MANAGEMENT
@router.post("/wallet/add-money")
def add_money_to_wallet(transaction: WalletTransaction):
    """Add money to driver wallet"""
    try:
        with engine.connect() as conn:
            # Get current balance
            current_balance = conn.execute(text("""
                SELECT wallet_balance FROM drivers WHERE driver_id = :id
            """), {"id": transaction.driver_id}).fetchone()
            
            if not current_balance:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            new_balance = float(current_balance.wallet_balance or 0) + float(transaction.amount)
            
            # Update driver balance
            conn.execute(text("""
                UPDATE drivers SET wallet_balance = :balance, updated_at = now()
                WHERE driver_id = :id
            """), {"balance": new_balance, "id": transaction.driver_id})
            
            # Add wallet transaction record
            conn.execute(text("""
                INSERT INTO wallet_transactions (driver_id, transaction_type, amount, balance_after, description, reference_id)
                VALUES (:driver_id, :type, :amount, :balance, :desc, :ref)
            """), {
                "driver_id": transaction.driver_id,
                "type": transaction.transaction_type,
                "amount": transaction.amount,
                "balance": new_balance,
                "desc": transaction.description,
                "ref": transaction.reference_id
            })
            
            conn.commit()
            return {"message": "Money added successfully", "new_balance": new_balance}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TARIFF MANAGEMENT
@router.post("/tariffs")
def create_tariff(tariff: TariffCreate):
    """Create new tariff configuration"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                INSERT INTO vehicle_tariff_config (vehicle_type, base_fare, per_km_rate, per_minute_rate,
                                                 minimum_fare, surge_multiplier, description, is_active)
                VALUES (:type, :base, :km_rate, :min_rate, :min_fare, :surge, :desc, true)
                RETURNING tariff_id
            """), {
                "type": tariff.vehicle_type,
                "base": tariff.base_fare,
                "km_rate": tariff.per_km_rate,
                "min_rate": tariff.per_minute_rate,
                "min_fare": tariff.minimum_fare,
                "surge": tariff.surge_multiplier,
                "desc": tariff.description
            })
            conn.commit()
            tariff_id = result.fetchone()[0]
            return {"message": "Tariff created successfully", "tariff_id": str(tariff_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/tariffs/{tariff_id}")
def update_tariff(tariff_id: str, tariff: TariffCreate):
    """Update tariff configuration"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE vehicle_tariff_config 
                SET vehicle_type = :type, base_fare = :base, per_km_rate = :km_rate,
                    per_minute_rate = :min_rate, minimum_fare = :min_fare, 
                    surge_multiplier = :surge, description = :desc, updated_at = now()
                WHERE tariff_id = :id
            """), {
                "id": tariff_id,
                "type": tariff.vehicle_type,
                "base": tariff.base_fare,
                "km_rate": tariff.per_km_rate,
                "min_rate": tariff.per_minute_rate,
                "min_fare": tariff.minimum_fare,
                "surge": tariff.surge_multiplier,
                "desc": tariff.description
            })
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Tariff not found")
            
            return {"message": "Tariff updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# DASHBOARD ENDPOINTS
@router.get("/dashboard/stats")
def get_dashboard_stats():
    """Get admin dashboard statistics"""
    try:
        with engine.connect() as conn:
            # Driver stats
            driver_stats = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_drivers,
                    COUNT(CASE WHEN is_active = true THEN 1 END) as active_drivers,
                    COUNT(CASE WHEN kyc_verified = true THEN 1 END) as verified_drivers
                FROM drivers
            """)).fetchone()
            
            # Trip stats
            trip_stats = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_trips,
                    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_trips,
                    COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_trips,
                    COUNT(CASE WHEN status = 'cancelled' THEN 1 END) as cancelled_trips,
                    SUM(CASE WHEN status = 'completed' THEN fare_amount ELSE 0 END) as total_revenue
                FROM trips
            """)).fetchone()
            
            # Vehicle stats
            vehicle_stats = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_vehicles,
                    COUNT(CASE WHEN is_active = true THEN 1 END) as active_vehicles
                FROM vehicles
            """)).fetchone()
            
            return {
                "drivers": {
                    "total": driver_stats.total_drivers,
                    "active": driver_stats.active_drivers,
                    "verified": driver_stats.verified_drivers
                },
                "trips": {
                    "total": trip_stats.total_trips,
                    "completed": trip_stats.completed_trips,
                    "pending": trip_stats.pending_trips,
                    "cancelled": trip_stats.cancelled_trips,
                    "total_revenue": float(trip_stats.total_revenue or 0)
                },
                "vehicles": {
                    "total": vehicle_stats.total_vehicles,
                    "active": vehicle_stats.active_vehicles
                }
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reports/daily")
def get_daily_report(date: Optional[str] = Query(None)):
    """Get daily report for specific date"""
    try:
        target_date = date or datetime.now().strftime('%Y-%m-%d')
        
        with engine.connect() as conn:
            report = conn.execute(text("""
                SELECT 
                    DATE(created_at) as report_date,
                    COUNT(*) as total_trips,
                    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_trips,
                    SUM(CASE WHEN status = 'completed' THEN fare_amount ELSE 0 END) as revenue,
                    AVG(CASE WHEN status = 'completed' THEN fare_amount END) as avg_fare
                FROM trips 
                WHERE DATE(created_at) = :date
                GROUP BY DATE(created_at)
            """), {"date": target_date}).fetchone()
            
            if not report:
                return {"date": target_date, "total_trips": 0, "completed_trips": 0, "revenue": 0, "avg_fare": 0}
            
            return {
                "date": str(report.report_date),
                "total_trips": report.total_trips,
                "completed_trips": report.completed_trips,
                "revenue": float(report.revenue or 0),
                "avg_fare": float(report.avg_fare or 0)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))