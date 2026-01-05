"""Test Supabase database connection"""
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def test_connection():
    try:
        # Parse DATABASE_URL
        db_url = os.getenv("DATABASE_URL")
        print(f"Testing connection to: {db_url.split('@')[1] if '@' in db_url else 'Unknown'}")
        
        # Direct psycopg2 connection test
        conn = psycopg2.connect(
            host="db.ieqirzpajnswzukifvgn.supabase.co",
            port=5432,
            database="postgres",
            user="postgres",
            password="Praveen@#9080",
            connect_timeout=10
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✅ Connection successful! PostgreSQL version: {version[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    test_connection()