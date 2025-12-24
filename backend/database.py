import os
from pathlib import Path  # <--- Make sure this is here!
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import Optional

# This tells Python: "Go up one level from this file, then look for .env"
# This works regardless of where you run the terminal from.
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

url: str = os.getenv("SUPABASE_URL")
key: str = os.getenv("SUPABASE_ANON_KEY")

# Safety check: Stop the app if keys are missing
if not url or not key:
    raise ValueError(f"Supabase keys not found. Checked: {env_path}")

# Create a single instance of the Supabase client (for service role operations)
supabase: Client = create_client(url, key)

def get_user_supabase_client(token: str) -> Client:
    """Create a Supabase client authenticated with user's JWT token for RLS"""
    # Create a new client instance
    client = create_client(url, key)
    # Set the Authorization header for RLS
    # The postgrest client needs the token in the Authorization header
    try:
        # Method 1: Set headers on postgrest directly (this is the correct way)
        client.postgrest.headers.update({
            "Authorization": f"Bearer {token}",
            "apikey": key  # Also need the anon key for Supabase
        })
        
        # Method 2: Also set on the session (httpx.Client) if available
        if hasattr(client.postgrest, 'session'):
            session = client.postgrest.session
            if hasattr(session, 'headers'):
                # httpx.Client.headers is a dict-like object
                session.headers.update({
                    "Authorization": f"Bearer {token}",
                    "apikey": key
                })
    except Exception as e:
        print(f"⚠️ Could not set auth token: {str(e)}")
        import traceback
        traceback.print_exc()
    return client