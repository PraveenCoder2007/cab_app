"""
Vehicles API router
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.vehicle import Vehicle
from app.schemas import Vehicle as VehicleSchema

router = APIRouter()

@router.get("/", response_model=List[VehicleSchema])
def get_vehicles(db: Session = Depends(get_db)):
    """Get all vehicles"""
    vehicles = db.query(Vehicle).all()
    return vehicles

@router.get("/driver/{driver_id}", response_model=List[VehicleSchema])
def get_vehicles_by_driver(driver_id: UUID, db: Session = Depends(get_db)):
    """Get vehicles by driver ID"""
    vehicles = db.query(Vehicle).filter(Vehicle.driver_id == driver_id).all()
    return vehicles