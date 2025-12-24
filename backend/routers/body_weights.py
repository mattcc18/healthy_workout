from fastapi import APIRouter, Depends, HTTPException
from backend.database import supabase
from backend.auth import get_current_user
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/body-weights", tags=["Body Weights"])

class BodyWeightCreate(BaseModel):
    weight_kg: float
    recorded_at: Optional[str] = None  # ISO string format

@router.get("", include_in_schema=True)
async def get_body_weights(user = Depends(get_current_user)):
    """Get all body weight entries for the user"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    response = user_client.table("body_weights") \
        .select("*") \
        .eq("user_id", user.id) \
        .order("recorded_at", desc=True) \
        .execute()
    
    return {"body_weights": response.data}

@router.post("", include_in_schema=True)
async def create_body_weight(body_weight: BodyWeightCreate, user = Depends(get_current_user)):
    """Create a new body weight entry"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    body_weight_dict = {
        "user_id": user.id,
        "weight_kg": body_weight.weight_kg,
        "recorded_at": body_weight.recorded_at or datetime.utcnow().isoformat()
    }
    
    response = user_client.table("body_weights").insert(body_weight_dict).execute()
    
    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to create body weight entry")
    
    return {"status": "success", "body_weight": response.data[0]}

