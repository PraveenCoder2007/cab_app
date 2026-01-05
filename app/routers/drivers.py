"""
Drivers API router
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.driver import Driver
from app.schemas import Driver as DriverSchema

router = APIRouter()

@router.get("/", response_model=List[DriverSchema])
def get_drivers(db: Session = Depends(get_db)):
    """Get all drivers"""
    try:
        drivers = db.query(Driver).all()
        return drivers
    except Exception as e:
        print(f"Error querying drivers: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@router.get("/{driver_id}", response_model=DriverSchema)
def get_driver(driver_id: UUID, db: Session = Depends(get_db)):
    """Get driver by ID"""
    try:
        driver = db.query(Driver).filter(Driver.driver_id == driver_id).first()
        if not driver:
            raise HTTPException(status_code=404, detail="Driver not found")
        return driver
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error querying driver: {e}")
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")