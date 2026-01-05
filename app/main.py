"""  
FastAPI main application entry point for Cab Driver Trip Management
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import drivers, vehicles, trips, trip_requests, payments, wallets, tariffs

# Global variable to track database status
db_connected = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global db_connected
    
    # Startup
    from app.database import engine
    from app.database import Base
    import asyncio
    
    async def init_database():
        global db_connected
        try:
            # Test database connection with proper SQLAlchemy syntax
            from sqlalchemy import text
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            # Skip table creation to avoid relationship issues
            # Base.metadata.create_all(bind=engine)
            db_connected = True
            print("✅ Database connected successfully")
        except Exception as e:
            db_connected = False
            print(f"❌ Database connection failed: {e}")
            print("🔧 Troubleshooting steps:")
            print("   1. Check Supabase project is active (not paused)")
            print("   2. Verify DATABASE_URL in .env file")
            print("   3. Test network connectivity")
            print("   4. API will continue in offline mode")
    
    # Run database initialization
    await init_database()
    
    yield
    
    # Shutdown
    print("🔄 Application shutting down...")

app = FastAPI(
    title="Cab Driver Trip Management API",
    description="Production-ready FastAPI backend for managing cab drivers and trips",
    version="1.0.0",
    lifespan=lifespan
)

# Include comprehensive cab API with all admin functions
from app.routers import cab_api, driver_mobile_api
app.include_router(cab_api.router, prefix="/api", tags=["cab-api"])
app.include_router(driver_mobile_api.router, prefix="/api", tags=["driver-mobile-api"])

@app.get("/api/tables/check")
def check_all_tables():
    """Check what tables exist in the database"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name
            """))
            tables = [row.table_name for row in result]
            return {"tables": tables, "count": len(tables)}
    except Exception as e:
        return {"error": str(e)}

@app.get("/test/drivers")
def test_drivers():
    """Simple test endpoint to get drivers data"""
    try:
        from app.database import engine
        from sqlalchemy import text
        with engine.connect() as conn:
            result = conn.execute(text("SELECT * FROM drivers LIMIT 5"))
            drivers = [dict(row._mapping) for row in result]
            return {"drivers": drivers, "count": len(drivers)}
    except Exception as e:
        return {"error": str(e)}

@app.get("/debug/drivers-table")
def debug_drivers_table():
    """Debug endpoint to check drivers table structure"""
    try:
        from app.database import engine
        from sqlalchemy import text
        with engine.connect() as conn:
            # Check table structure
            result = conn.execute(text("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'drivers'
                ORDER BY ordinal_position
            """))
            columns = [dict(row._mapping) for row in result]
            return {"columns": columns}
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
def read_root():
    return {
        "message": "Cab Driver Trip Management API",
        "status": "online",
        "database": "connected" if db_connected else "offline",
        "database_status": db_connected
    }

@app.get("/health")
def health_check():
    """Health check endpoint that doesn't require database"""
    return {
        "status": "healthy", 
        "message": "API is running",
        "database": "connected" if db_connected else "offline",
        "endpoints": "available" if db_connected else "limited"
    }

