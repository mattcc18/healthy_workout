from fastapi import APIRouter, Depends, HTTPException
from backend.database import supabase
from backend.auth import get_current_user
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/exercises", tags=["Exercises"])

class ExerciseCreate(BaseModel):
    name: str
    exercise_type_code: Optional[str] = None
    equipment_type: Optional[str] = None

class ExerciseUpdate(BaseModel):
    name: Optional[str] = None
    exercise_type_code: Optional[str] = None
    equipment_type: Optional[str] = None

@router.get("", include_in_schema=True)
async def get_exercises(user = Depends(get_current_user)):
    """Get all exercises (both verified and user's custom exercises)"""
    # Use user's authenticated client for RLS (needed for user's custom exercises)
    user_client = user.get_supabase_client()
    
    # Get verified exercises (can use global client, but use user_client for consistency)
    verified_resp = user_client.table("exercises") \
        .select("*, exercise_types(*), exercise_body_parts(body_parts(*))") \
        .eq("is_verified", True) \
        .execute()
    
    # Get user's custom exercises (needs RLS)
    user_exercises_resp = user_client.table("exercises") \
        .select("*, exercise_types(*), exercise_body_parts(body_parts(*))") \
        .eq("user_id", user.id) \
        .execute()
    
    all_exercises = verified_resp.data + user_exercises_resp.data
    
    return {"exercises": all_exercises}

@router.post("", include_in_schema=True)
async def create_exercise(exercise: ExerciseCreate, user = Depends(get_current_user)):
    """Create a custom exercise"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    exercise_dict = {
        "name": exercise.name,
        "user_id": user.id,
        "exercise_type_code": exercise.exercise_type_code,
        "equipment_type": exercise.equipment_type,
        "is_verified": False
    }
    
    response = user_client.table("exercises").insert(exercise_dict).execute()
    
    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to create exercise")
    
    # Fetch with relations
    exercise_resp = user_client.table("exercises") \
        .select("*, exercise_types(*), exercise_body_parts(body_parts(*))") \
        .eq("id", response.data[0]['id']) \
        .single() \
        .execute()
    
    return {"status": "success", "exercise": exercise_resp.data}

@router.put("/{exercise_id}", include_in_schema=True)
async def update_exercise(exercise_id: str, exercise: ExerciseUpdate, user = Depends(get_current_user)):
    """Update a custom exercise"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify exercise belongs to user and is not verified
    exercise_resp = user_client.table("exercises") \
        .select("*") \
        .eq("id", exercise_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not exercise_resp.data:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    if exercise_resp.data.get("is_verified", False):
        raise HTTPException(status_code=403, detail="Cannot edit verified exercises")
    
    # Build update dict (only include non-None fields)
    update_dict = exercise.dict(exclude_unset=True)
    update_data = {}
    for k, v in update_dict.items():
        if v is not None:
            update_data[k] = v
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Update exercise
    update_resp = user_client.table("exercises") \
        .update(update_data) \
        .eq("id", exercise_id) \
        .eq("user_id", user.id) \
        .execute()
    
    if not update_resp.data:
        raise HTTPException(status_code=400, detail="Failed to update exercise")
    
    # Fetch updated exercise with relations
    updated_exercise_resp = user_client.table("exercises") \
        .select("*, exercise_types(*), exercise_body_parts(body_parts(*))") \
        .eq("id", exercise_id) \
        .single() \
        .execute()
    
    return {"status": "success", "exercise": updated_exercise_resp.data}

@router.delete("/{exercise_id}", include_in_schema=True)
async def delete_exercise(exercise_id: str, user = Depends(get_current_user)):
    """Delete a custom exercise"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify exercise belongs to user and is not verified
    exercise_resp = user_client.table("exercises") \
        .select("*") \
        .eq("id", exercise_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not exercise_resp.data:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    if exercise_resp.data.get("is_verified", False):
        raise HTTPException(status_code=403, detail="Cannot delete verified exercises")
    
    # Delete exercise (cascade will handle exercise_body_parts)
    delete_resp = user_client.table("exercises") \
        .delete() \
        .eq("id", exercise_id) \
        .eq("user_id", user.id) \
        .execute()
    
    return {"status": "success", "message": "Exercise deleted"}

