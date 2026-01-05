"""Test available endpoints"""
import requests

base_url = "http://127.0.0.1:8000"

endpoints_to_test = [
    "/",
    "/health", 
    "/drivers",
    "/vehicles",
    "/trips"
]

for endpoint in endpoints_to_test:
    try:
        response = requests.get(f"{base_url}{endpoint}")
        print(f"{endpoint}: {response.status_code} - {response.text[:100]}")
    except Exception as e:
        print(f"{endpoint}: ERROR - {e}")