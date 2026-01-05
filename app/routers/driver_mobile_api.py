"""
Mobile Driver API for Cab Driver Mobile App
"""
from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from sqlalchemy import text
from app.database import engine

router = APIRouter()

# PYDANTIC MODELS FOR MOBILE APP
class DriverLogin(BaseModel):
    phone_number: str
    # In real app, you'd have password/OTP verification

class LocationUpdate(BaseModel):
    driver_id: str
    latitude: float
    longitude: float
    address: Optional[str] = None

class TripResponse(BaseModel):
    trip_id: str
    driver_id: str
    response: str  # accept, reject
    estimated_arrival: Optional[int] = None  # minutes

class TripStatusUpdate(BaseModel):
    trip_id: str
    status: str  # arrived, started, completed
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None

# DRIVER AUTHENTICATION
@router.post("/driver/login")
def driver_login(login: DriverLogin):
    """Driver login with phone number"""
    try:
        with engine.connect() as conn:
            driver = conn.execute(text("""
                SELECT driver_id, name, phone_number, is_active, kyc_verified, wallet_balance
                FROM drivers WHERE phone_number = :phone AND is_active = true
            """), {"phone": login.phone_number}).fetchone()
            
            if not driver:
                raise HTTPException(status_code=404, detail="Driver not found or inactive")
            
            return {
                "success": True,
                "driver": {
                    "driver_id": str(driver.driver_id),
                    "name": driver.name,
                    "phone_number": driver.phone_number,
                    "is_active": driver.is_active,
                    "kyc_verified": driver.kyc_verified,
                    "wallet_balance": float(driver.wallet_balance or 0)
                }
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# DRIVER PROFILE
@router.get("/driver/{driver_id}/profile")
def get_driver_profile(driver_id: str):
    """Get driver profile for mobile app"""
    try:
        with engine.connect() as conn:
            driver = conn.execute(text("""
                SELECT driver_id, name, phone_number, email, is_active, kyc_verified,
                       primary_location, profile_url, wallet_balance, licence_number,
                       licence_expiry, created_at
                FROM drivers WHERE driver_id = :id
            """), {"id": driver_id}).fetchone()
            
            if not driver:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            # Get driver's vehicles
            vehicles = conn.execute(text("""
                SELECT vehicle_id, license_plate, make, model, year, color, vehicle_type, is_active
                FROM vehicles WHERE driver_id = :id
            """), {"id": driver_id}).fetchall()
            
            return {
                "profile": dict(driver._mapping),
                "vehicles": [dict(v._mapping) for v in vehicles]
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/driver/{driver_id}/location")
def update_driver_location(driver_id: str, location: LocationUpdate):
    """Update driver's current location"""
    try:
        with engine.connect() as conn:
            # In a real app, you'd store this in a separate locations table
            # For now, we'll update the primary_location field
            result = conn.execute(text("""
                UPDATE drivers 
                SET primary_location = :address, updated_at = now()
                WHERE driver_id = :id
            """), {
                "id": driver_id,
                "address": location.address or f"Lat: {location.latitude}, Lng: {location.longitude}"
            })
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            return {"message": "Location updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# TRIP MANAGEMENT FOR DRIVERS
@router.get("/driver/{driver_id}/trips/pending")
def get_pending_trips(driver_id: str):
    """Get pending trip requests for driver"""
    try:
        with engine.connect() as conn:
            trips = conn.execute(text("""
                SELECT t.trip_id, t.passenger_name, t.passenger_phone, t.pickup_location,
                       t.dropoff_location, t.fare_amount, t.distance_km, t.requested_at,
                       tdr.status as request_status
                FROM trips t
                LEFT JOIN trip_driver_requests tdr ON t.trip_id = tdr.trip_id AND tdr.driver_id = :driver_id
                WHERE t.status = 'pending' 
                ORDER BY t.requested_at DESC
                LIMIT 10
            """), {"driver_id": driver_id}).fetchall()
            
            return {
                "pending_trips": [dict(trip._mapping) for trip in trips],
                "count": len(trips)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/driver/{driver_id}/trips/active")
def get_active_trips(driver_id: str):
    """Get driver's active trips"""
    try:
        with engine.connect() as conn:
            trips = conn.execute(text("""
                SELECT trip_id, passenger_name, passenger_phone, pickup_location,
                       dropoff_location, fare_amount, distance_km, status, 
                       requested_at, started_at
                FROM trips 
                WHERE driver_id = :id AND status IN ('accepted', 'in_progress')
                ORDER BY requested_at DESC
            """), {"id": driver_id}).fetchall()
            
            return {
                "active_trips": [dict(trip._mapping) for trip in trips],
                "count": len(trips)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/driver/{driver_id}/trips/history")
def get_trip_history(driver_id: str, limit: int = 20):
    """Get driver's trip history"""
    try:
        with engine.connect() as conn:
            trips = conn.execute(text("""
                SELECT trip_id, passenger_name, pickup_location, dropoff_location,
                       fare_amount, distance_km, status, requested_at, completed_at
                FROM trips 
                WHERE driver_id = :id AND status IN ('completed', 'cancelled')
                ORDER BY completed_at DESC, requested_at DESC
                LIMIT :limit
            """), {"id": driver_id, "limit": limit}).fetchall()
            
            return {
                "trip_history": [dict(trip._mapping) for trip in trips],
                "count": len(trips)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/driver/trip/respond")
def respond_to_trip(response: TripResponse):
    """Driver responds to trip request"""
    try:
        with engine.connect() as conn:
            # Insert or update trip driver request
            conn.execute(text("""
                INSERT INTO trip_driver_requests (trip_id, driver_id, status, responded_at)
                VALUES (:trip_id, :driver_id, :response, now())
                ON CONFLICT (trip_id, driver_id) 
                DO UPDATE SET status = :response, responded_at = now()
            """), {
                "trip_id": response.trip_id,
                "driver_id": response.driver_id,
                "response": response.response
            })
            
            # If accepted, update trip status
            if response.response == "accept":
                conn.execute(text("""
                    UPDATE trips 
                    SET status = 'accepted', driver_id = :driver_id, updated_at = now()
                    WHERE trip_id = :trip_id
                """), {
                    "trip_id": response.trip_id,
                    "driver_id": response.driver_id
                })
            
            conn.commit()
            return {"message": f"Trip {response.response}ed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/driver/trip/update-status")
def update_trip_status(status_update: TripStatusUpdate):
    """Update trip status (arrived, started, completed)"""
    try:
        with engine.connect() as conn:
            update_fields = ["status = :status", "updated_at = now()"]
            params = {
                "trip_id": status_update.trip_id,
                "status": status_update.status
            }
            
            if status_update.status == "started":
                update_fields.append("started_at = now()")
            elif status_update.status == "completed":
                update_fields.append("completed_at = now()")
            
            query = f"UPDATE trips SET {', '.join(update_fields)} WHERE trip_id = :trip_id"
            
            result = conn.execute(text(query), params)
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Trip not found")
            
            return {"message": f"Trip status updated to {status_update.status}"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# EARNINGS AND WALLET
@router.get("/driver/{driver_id}/earnings/today")
def get_today_earnings(driver_id: str):
    """Get driver's today earnings"""
    try:
        with engine.connect() as conn:
            earnings = conn.execute(text("""
                SELECT 
                    COUNT(*) as trips_completed,
                    SUM(fare_amount) as total_earnings,
                    AVG(fare_amount) as avg_fare
                FROM trips 
                WHERE driver_id = :id 
                AND status = 'completed' 
                AND DATE(completed_at) = CURRENT_DATE
            """), {"id": driver_id}).fetchone()
            
            return {
                "date": datetime.now().strftime('%Y-%m-%d'),
                "trips_completed": earnings.trips_completed or 0,
                "total_earnings": float(earnings.total_earnings or 0),
                "avg_fare": float(earnings.avg_fare or 0)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/driver/{driver_id}/earnings/weekly")
def get_weekly_earnings(driver_id: str):
    """Get driver's weekly earnings"""
    try:
        with engine.connect() as conn:
            earnings = conn.execute(text("""
                SELECT 
                    COUNT(*) as trips_completed,
                    SUM(fare_amount) as total_earnings,
                    AVG(fare_amount) as avg_fare
                FROM trips 
                WHERE driver_id = :id 
                AND status = 'completed' 
                AND completed_at >= CURRENT_DATE - INTERVAL '7 days'
            """), {"id": driver_id}).fetchone()
            
            return {
                "period": "Last 7 days",
                "trips_completed": earnings.trips_completed or 0,
                "total_earnings": float(earnings.total_earnings or 0),
                "avg_fare": float(earnings.avg_fare or 0)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/driver/{driver_id}/wallet/transactions")
def get_wallet_transactions(driver_id: str, limit: int = 20):
    """Get driver's wallet transactions"""
    try:
        with engine.connect() as conn:
            transactions = conn.execute(text("""
                SELECT transaction_id, transaction_type, amount, balance_after, 
                       description, reference_id, created_at
                FROM wallet_transactions 
                WHERE driver_id = :id 
                ORDER BY created_at DESC 
                LIMIT :limit
            """), {"id": driver_id, "limit": limit}).fetchall()
            
            return {
                "transactions": [dict(t._mapping) for t in transactions],
                "count": len(transactions)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# DRIVER STATUS MANAGEMENT
@router.post("/driver/{driver_id}/go-online")
def go_online(driver_id: str):
    """Set driver status to online"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE drivers 
                SET is_active = true, updated_at = now()
                WHERE driver_id = :id
            """), {"id": driver_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            return {"message": "Driver is now online", "status": "online"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/driver/{driver_id}/go-offline")
def go_offline(driver_id: str):
    """Set driver status to offline"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                UPDATE drivers 
                SET is_active = false, updated_at = now()
                WHERE driver_id = :id
            """), {"id": driver_id})
            conn.commit()
            
            if result.rowcount == 0:
                raise HTTPException(status_code=404, detail="Driver not found")
            
            return {"message": "Driver is now offline", "status": "offline"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))