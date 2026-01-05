"""
Tariffs API router
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.tariff import VehicleTariffConfig
from app.schemas import VehicleTariffConfig as VehicleTariffConfigSchema

router = APIRouter()

@router.get("/", response_model=List[VehicleTariffConfigSchema])
def get_tariffs(db: Session = Depends(get_db)):
    """Get all vehicle tariff configurations"""
    tariffs = db.query(VehicleTariffConfig).all()
    return tariffs