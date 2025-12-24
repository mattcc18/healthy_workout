import sys
import os
# Adds the root directory to the search path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import supabase
# ... rest of your code

def test_connection():
    try:
        # This is a simple query to fetch your exercise library
        response = supabase.table("exercises").select("*").limit(5).execute()
        
        print("✅ Connection Successful!")
        print(f"Fetched {len(response.data)} exercises.")
        for ex in response.data:
            print(f"- {ex['name']}")
            
    except Exception as e:
        print("❌ Connection Failed")
        print(f"Error: {e}")

if __name__ == "__main__":
    test_connection()