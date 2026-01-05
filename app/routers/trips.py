"""
Trips API router
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.trip import Trip
from app.schemas import Trip as TripSchema

router = APIRouter()

@router.get("/", response_model=List[TripSchema])
def get_trips(db: Session = Depends(get_db)):
    """Get all trips"""
    trips = db.query(Trip).all()
    return trips

@router.get("/{trip_id}", response_model=TripSchema)
def get_trip(trip_id: UUID, db: Session = Depends(get_db)):
    """Get trip by ID"""
    trip = db.query(Trip).filter(Trip.id == trip_id).first()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip