"""
Wallet API router
"""
from typing import List
from uuid import UUID
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.wallet import WalletTransaction
from app.schemas import WalletTransaction as WalletTransactionSchema, WalletBalance

router = APIRouter()

@router.get("/", response_model=List[WalletTransactionSchema])
def get_wallet_transactions(db: Session = Depends(get_db)):
    """Get all wallet transactions"""
    transactions = db.query(WalletTransaction).all()
    return transactions

@router.get("/driver/{driver_id}", response_model=List[WalletTransactionSchema])
def get_wallet_transactions_by_driver(driver_id: UUID, db: Session = Depends(get_db)):
    """Get wallet transactions by driver ID"""
    transactions = db.query(WalletTransaction).filter(WalletTransaction.driver_id == driver_id).all()
    return transactions

@router.get("/driver/{driver_id}/balance", response_model=WalletBalance)
def get_driver_wallet_balance(driver_id: UUID, db: Session = Depends(get_db)):
    """Get current wallet balance for driver"""
    latest_transaction = db.query(WalletTransaction).filter(
        WalletTransaction.driver_id == driver_id
    ).order_by(WalletTransaction.created_at.desc()).first()
    
    balance = latest_transaction.balance_after if latest_transaction else Decimal('0.00')
    
    return WalletBalance(driver_id=driver_id, balance=balance)