import requests
import os

# Test Supabase REST API access
project_url = "https://ieqirzpajnswzukifvgn.supabase.co"
anon_key = "your_anon_key_here"  # Get from Supabase dashboard

try:
    response = requests.get(f"{project_url}/rest/v1/", timeout=10)
    print(f"REST API Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ Supabase REST API is accessible")
        print("Consider using Supabase client instead of direct PostgreSQL")
    else:
        print("❌ REST API not accessible")
except Exception as e:
    print(f"❌ REST API failed: {e}")

# Test basic connectivity
try:
    response = requests.get("https://supabase.com", timeout=5)
    print(f"Supabase.com accessible: {response.status_code == 200}")
except:
    print("❌ Cannot reach supabase.com - network issue")