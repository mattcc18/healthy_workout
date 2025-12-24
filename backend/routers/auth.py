from fastapi import APIRouter, HTTPException
from backend.database import supabase
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["Auth"])

class AuthRequest(BaseModel):
    email: str
    password: str

@router.post("/signup")
def signup(details: AuthRequest):
    try:
        response = supabase.auth.sign_up({
            "email": details.email, 
            "password": details.password
        })
        return {
            "access_token": response.session.access_token if response.session else None,
            "refresh_token": response.session.refresh_token if response.session else None,
            "user_id": response.user.id,
            "email": response.user.email,
            "message": "Success! Check email for confirmation."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login")
def login(details: AuthRequest):
    try:
        response = supabase.auth.sign_in_with_password({
            "email": details.email,
            "password": details.password
        })
        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "user_id": response.user.id,
            "email": response.user.email
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail="Login failed.")