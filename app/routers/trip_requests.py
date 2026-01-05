"""
Trip Driver Requests API router
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.trip_driver_request import TripDriverRequest
from app.schemas import TripDriverRequest as TripDriverRequestSchema

router = APIRouter()

@router.get("/", response_model=List[TripDriverRequestSchema])
def get_trip_requests(db: Session = Depends(get_db)):
    """Get all trip driver requests"""
    requests = db.query(TripDriverRequest).all()
    return requests

@router.get("/trip/{trip_id}", response_model=List[TripDriverRequestSchema])
def get_trip_requests_by_trip(trip_id: UUID, db: Session = Depends(get_db)):
    """Get trip driver requests by trip ID"""
    requests = db.query(TripDriverRequest).filter(TripDriverRequest.trip_id == trip_id).all()
    return requests