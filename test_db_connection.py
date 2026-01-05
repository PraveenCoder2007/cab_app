#!/usr/bin/env python3
"""
Database connection test script
Run this to diagnose database connectivity issues
"""
import os
import sys
from dotenv import load_dotenv
import psycopg2
from urllib.parse import urlparse

def test_database_connection():
    """Test database connection with detailed diagnostics"""
    load_dotenv()
    
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ DATABASE_URL not found in environment variables")
        return False
    
    print(f"🔍 Testing connection to: {database_url.split('@')[1] if '@' in database_url else 'hidden'}")
    
    try:
        # Parse URL to get components
        parsed = urlparse(database_url)
        
        print(f"📍 Host: {parsed.hostname}")
        print(f"📍 Port: {parsed.port}")
        print(f"📍 Database: {parsed.path[1:] if parsed.path else 'postgres'}")
        print(f"📍 Username: {parsed.username}")
        
        # Test connection
        print("\n🔄 Attempting connection...")
        
        # Use psycopg2 directly for testing
        conn_string = database_url.replace("postgresql+psycopg2://", "postgresql://")
        
        conn = psycopg2.connect(
            conn_string,
            connect_timeout=10
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        
        print(f"✅ Connection successful!")
        print(f"📊 PostgreSQL version: {version[0]}")
        
        cursor.close()
        conn.close()
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Connection failed: {e}")
        print("\n🔧 Troubleshooting suggestions:")
        print("   1. Check if Supabase project is paused/inactive")
        print("   2. Verify DATABASE_URL format and credentials")
        print("   3. Test network connectivity (ping db.ieqirzpajnswzukifvgn.supabase.co)")
        print("   4. Check firewall/proxy settings")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Database Connection Test")
    print("=" * 40)
    
    success = test_database_connection()
    
    if success:
        print("\n🎉 Database connection is working!")
        sys.exit(0)
    else:
        print("\n💡 Fix the connection issues above and try again")
        sys.exit(1)