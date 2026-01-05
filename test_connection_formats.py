#!/usr/bin/env python3
"""
Test different Supabase connection formats
"""
import os
from dotenv import load_dotenv
import psycopg2

def test_connection_formats():
    """Test various connection string formats"""
    load_dotenv()
    
    # Base credentials
    host = "db.ieqirzpajnswzukifvgn.supabase.co"
    port = "5432"
    database = "postgres"
    username = "postgres"
    password = "Praveen%40%409080"  # URL encoded
    password_plain = "Praveen@@9080"  # Plain text
    
    connection_strings = [
        # Format 1: Standard PostgreSQL with SSL
        f"postgresql://{username}:{password}@{host}:{port}/{database}?sslmode=require",
        
        # Format 2: With SSL prefer
        f"postgresql://{username}:{password}@{host}:{port}/{database}?sslmode=prefer",
        
        # Format 3: Plain text password
        f"postgresql://{username}:{password_plain}@{host}:{port}/{database}?sslmode=require",
        
        # Format 4: With connection timeout
        f"postgresql://{username}:{password}@{host}:{port}/{database}?sslmode=require&connect_timeout=10",
        
        # Format 5: Disable SSL (not recommended for production)
        f"postgresql://{username}:{password}@{host}:{port}/{database}?sslmode=disable",
    ]
    
    for i, conn_str in enumerate(connection_strings, 1):
        print(f"\n🔄 Testing Format {i}:")
        print(f"   Connection: {conn_str.replace(password, '***').replace(password_plain, '***')}")
        
        try:
            conn = psycopg2.connect(conn_str, connect_timeout=10)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            
            print(f"   ✅ SUCCESS! Connection established")
            
            cursor.close()
            conn.close()
            
            # Update .env file with working connection
            with open('.env', 'w') as f:
                f.write(f"# Working connection string\n")
                f.write(f"DATABASE_URL={conn_str}\n")
            
            print(f"   📝 Updated .env file with working connection string")
            return True
            
        except Exception as e:
            print(f"   ❌ FAILED: {e}")
    
    return False

if __name__ == "__main__":
    print("🔧 Testing Supabase Connection Formats")
    print("=" * 50)
    
    if test_connection_formats():
        print("\n🎉 Found working connection! Check your .env file.")
    else:
        print("\n💔 All connection attempts failed.")
        print("🔍 Possible issues:")
        print("   1. Supabase project is paused/inactive")
        print("   2. Network/firewall blocking connection")
        print("   3. Incorrect credentials")
        print("   4. IPv6 connectivity issues")