import os
from dotenv import load_dotenv
import psycopg2

load_dotenv()
url = os.getenv("DATABASE_URL")
print(f"Testing: {url}")

try:
    conn = psycopg2.connect(url, connect_timeout=15)
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    print("✅ SUCCESS - Connection works!")
    cursor.close()
    conn.close()
except Exception as e:
    print(f"❌ FAILED: {e}")