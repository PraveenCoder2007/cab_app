"""Simple Supabase connection test"""
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def test_supabase():
    print("Testing Supabase connection...")
    
    try:
        conn = psycopg2.connect(
            host="db.ieqirzpajnswzukifvgn.supabase.co",
            port=5432,
            database="postgres", 
            user="postgres",
            password="Praveen@#9080",
            connect_timeout=15
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        
        print("SUCCESS: Connected to Supabase!")
        print(f"Test query result: {result}")
        
        cursor.close()
        conn.close()
        
    except psycopg2.OperationalError as e:
        if "timeout" in str(e):
            print("TIMEOUT: Cannot reach Supabase server")
            print("Possible causes:")
            print("1. Supabase project is paused (check dashboard)")
            print("2. Network/firewall blocking connection")
            print("3. Wrong connection details")
        else:
            print(f"CONNECTION ERROR: {e}")
    except Exception as e:
        print(f"OTHER ERROR: {e}")

if __name__ == "__main__":
    test_supabase()