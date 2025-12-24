from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from backend.database import supabase, get_user_supabase_client
from supabase import Client
import os
import jwt
from typing import Optional

security = HTTPBearer()

class User:
    """Simple user object to match Supabase user structure"""
    def __init__(self, user_id: str, email: Optional[str] = None, token: Optional[str] = None):
        self.id = user_id
        self.email = email
        self.token = token  # Store token for RLS operations
    
    def get_supabase_client(self) -> Client:
        """Get a Supabase client authenticated with this user's token"""
        if not self.token:
            raise ValueError("User token not available")
        return get_user_supabase_client(self.token)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        
        # Decode JWT token (without verification for now - Supabase tokens are signed)
        # In production, verify with Supabase JWT secret
        try:
            # Decode without verification first to get user info
            # Supabase JWT secret would be needed for full verification
            decoded = jwt.decode(token, options={"verify_signature": False})
            user_id = decoded.get("sub")  # 'sub' is the user ID in Supabase JWTs
            email = decoded.get("email")
            
            if not user_id:
                print(f"❌ Token missing 'sub' claim. Token claims: {list(decoded.keys())}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token format: missing user ID",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            print(f"✅ Authenticated user: {user_id}")
            # Return a user object with the ID from the token and the token itself
            return User(user_id=user_id, email=email, token=token)
            
        except jwt.DecodeError as e:
            print(f"❌ JWT decode error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token format",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.InvalidTokenError as e:
            print(f"❌ Invalid JWT token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Auth error: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

