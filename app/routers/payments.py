"""
Payments API router
"""
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.payment import PaymentTransaction
from app.schemas import PaymentTransaction as PaymentTransactionSchema

router = APIRouter()

@router.get("/", response_model=List[PaymentTransactionSchema])
def get_payments(db: Session = Depends(get_db)):
    """Get all payment transactions"""
    payments = db.query(PaymentTransaction).all()
    return payments

@router.get("/driver/{driver_id}", response_model=List[PaymentTransactionSchema])
def get_payments_by_driver(driver_id: UUID, db: Session = Depends(get_db)):
    """Get payment transactions by driver ID"""
    payments = db.query(PaymentTransaction).filter(PaymentTransaction.driver_id == driver_id).all()
    return payments