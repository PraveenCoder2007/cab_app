"""Test FastAPI app without database dependencies"""
from fastapi import FastAPI

app = FastAPI(
    title="Cab Driver Trip Management API",
    description="Production-ready FastAPI backend for managing cab drivers and trips",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "Cab Driver Trip Management API"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "API is running"}

@app.get("/test-drivers")
def test_drivers():
    return {"message": "Drivers endpoint working", "data": []}

@app.get("/test-vehicles")
def test_vehicles():
    return {"message": "Vehicles endpoint working", "data": []}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)