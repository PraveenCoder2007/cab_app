#!/usr/bin/env python3
"""
Simple Supabase connection test
"""
import os
from dotenv import load_dotenv
import psycopg2

def test_supabase_connection():
    """Test Supabase connection with different formats"""
    load_dotenv()
    
    # Connection details
    host = "db.ieqirzpajnswzukifvgn.supabase.co"
    port = "5432"
    database = "postgres"
    username = "postgres"
    password_encoded = "Praveen%40%409080"  # URL encoded
    password_plain = "Praveen@@9080"  # Plain text
    
    # Test different connection strings
    test_configs = [
        {
            "name": "Standard with SSL require",
            "url": f"postgresql://{username}:{password_encoded}@{host}:{port}/{database}?sslmode=require"
        },
        {
            "name": "Plain password with SSL",
            "url": f"postgresql://{username}:{password_plain}@{host}:{port}/{database}?sslmode=require"
        },
        {
            "name": "SSL prefer mode",
            "url": f"postgresql://{username}:{password_encoded}@{host}:{port}/{database}?sslmode=prefer"
        },
        {
            "name": "No SSL (not recommended)",
            "url": f"postgresql://{username}:{password_encoded}@{host}:{port}/{database}?sslmode=disable"
        }
    ]
    
    print("Testing Supabase Connection Formats")
    print("=" * 40)
    
    for config in test_configs:
        print(f"\\nTesting: {config['name']}")
        
        try:
            conn = psycopg2.connect(config['url'], connect_timeout=15)
            cursor = conn.cursor()
            cursor.execute("SELECT version();")
            version = cursor.fetchone()
            
            print("SUCCESS! Connection established")
            print(f"PostgreSQL version: {version[0][:50]}...")
            
            # Update .env file
            with open('.env', 'w') as f:
                f.write(f"# Working Supabase connection\\n")
                f.write(f"DATABASE_URL={config['url']}\\n")
            
            print("Updated .env file with working connection")
            
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"FAILED: {str(e)[:100]}...")
    
    print("\\nAll connection attempts failed.")
    print("Possible issues:")
    print("1. Supabase project is paused - check dashboard")
    print("2. Network/firewall blocking connection")
    print("3. Incorrect password or credentials")
    return False

if __name__ == "__main__":
    if test_supabase_connection():
        print("\\nConnection fixed! Restart your FastAPI server.")
    else:
        print("\\nPlease check your Supabase project status.")