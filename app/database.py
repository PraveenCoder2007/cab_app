"""
Database configuration and session management
"""
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://user:password@localhost/cabapp")

# Supabase optimized engine settings with shorter timeouts
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "connect_timeout": 10,  # Reduced from 30
        "keepalives_idle": 300,  # Reduced from 600
        "keepalives_interval": 30,
        "keepalives_count": 3,
    },
    pool_size=3,  # Reduced from 5
    max_overflow=5,  # Reduced from 10
    pool_timeout=10,  # Reduced from 30
    pool_recycle=1800,  # Reduced from 3600
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()