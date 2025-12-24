from fastapi import APIRouter, Depends, HTTPException
from backend.database import supabase
from backend.auth import get_current_user
from backend.models.workout import (
    TemplateCreate, 
    TemplateUpdate, 
    TemplateExerciseCreate,
    TemplateExerciseUpdate,
    ExerciseReorderRequest
)

router = APIRouter(prefix="/templates", tags=["Templates"])

@router.post("", include_in_schema=True)
async def create_template(data: TemplateCreate, user = Depends(get_current_user)):
    try:
        # Use user's authenticated client for RLS
        user_client = user.get_supabase_client()
        
        # 1. Create the template header
        temp_resp = user_client.table("workout_templates").insert({
            "user_id": user.id,
            "name": data.name
        }).execute()
        
        if not temp_resp.data or len(temp_resp.data) == 0:
            raise HTTPException(status_code=500, detail="Failed to create template")
        
        template_id = temp_resp.data[0]['id']
        
        # 2. Add the exercises
        if data.exercises:
            exercises_to_insert = [{**ex.dict(), "template_id": template_id} for ex in data.exercises]
            user_client.table("workout_template_exercises").insert(exercises_to_insert).execute()
        
        # Fetch the complete template with exercises
        template_resp = user_client.table("workout_templates") \
            .select("*, workout_template_exercises(*, exercises(*))") \
            .eq("id", template_id) \
            .single() \
            .execute()
        
        if not template_resp.data:
            raise HTTPException(status_code=500, detail="Failed to fetch created template")
        
        return {"status": "success", "template": template_resp.data}
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        # Check if it's a unique constraint violation
        if "unique" in error_msg.lower() or "duplicate" in error_msg.lower():
            raise HTTPException(status_code=400, detail="A template with this name already exists")
        raise HTTPException(status_code=400, detail=f"Failed to create template: {error_msg}")

@router.get("", include_in_schema=True)
async def list_templates(user = Depends(get_current_user)):
    """Get all templates for the user"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("user_id", user.id) \
        .order("name") \
        .execute()
    return {"templates": response.data}

@router.get("/{template_id}")
async def get_template(template_id: str, user = Depends(get_current_user)):
    """Get a specific template by ID"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return {"status": "success", "template": response.data}

@router.put("/{template_id}")
async def update_template(template_id: str, update: TemplateUpdate, user = Depends(get_current_user)):
    """Update a template's name"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify template belongs to user
    template_resp = user_client.table("workout_templates") \
        .select("*") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not template_resp.data:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Build update dict (only include non-None fields)
    update_data = {}
    if update.name is not None:
        update_data["name"] = update.name
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Update template
    update_resp = user_client.table("workout_templates") \
        .update(update_data) \
        .eq("id", template_id) \
        .execute()
    
    if not update_resp.data:
        raise HTTPException(status_code=500, detail="Failed to update template")
    
    # Fetch updated template with exercises
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("id", template_id) \
        .single() \
        .execute()
    
    return {"status": "success", "template": response.data}

@router.delete("/{template_id}")
async def delete_template(template_id: str, user = Depends(get_current_user)):
    """Delete a template (cascades to template exercises, clears template_id from workout sessions)"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify template belongs to user (without .single() to handle 0 rows gracefully)
    template_resp = user_client.table("workout_templates") \
        .select("*") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .execute()
    
    # If template doesn't exist or already deleted, return success (idempotent)
    if not template_resp.data or len(template_resp.data) == 0:
        return {"status": "success", "message": "Template deleted"}
    
    # Clear template_id from any workout sessions that reference this template
    # This preserves workout history while removing the template reference
    user_client.table("workout_sessions") \
        .update({"template_id": None}) \
        .eq("template_id", template_id) \
        .execute()
    
    # Delete template (cascade will delete exercises)
    user_client.table("workout_templates") \
        .delete() \
        .eq("id", template_id) \
        .execute()
    
    return {"status": "success", "message": "Template deleted"}

@router.post("/{template_id}/exercises")
async def add_exercise_to_template(template_id: str, exercise: TemplateExerciseCreate, user = Depends(get_current_user)):
    """Add an exercise to a template"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify template belongs to user
    template_resp = user_client.table("workout_templates") \
        .select("*") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not template_resp.data:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # If order not provided, calculate next order
    if exercise.order is None:
        existing_exercises_resp = user_client.table("workout_template_exercises") \
            .select("order") \
            .eq("template_id", template_id) \
            .order("order", desc=True) \
            .limit(1) \
            .execute()
        
        next_order = 1
        if existing_exercises_resp.data and len(existing_exercises_resp.data) > 0:
            next_order = (existing_exercises_resp.data[0].get("order") or 0) + 1
        
        exercise_dict = exercise.dict()
        exercise_dict["order"] = next_order
    else:
        exercise_dict = exercise.dict()
    
    exercise_dict["template_id"] = template_id
    
    # Insert exercise
    user_client.table("workout_template_exercises").insert(exercise_dict).execute()
    
    # Fetch updated template
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("id", template_id) \
        .single() \
        .execute()
    
    return {"status": "success", "template": response.data}

@router.put("/{template_id}/exercises/reorder")
async def reorder_template_exercises(template_id: str, reorder: ExerciseReorderRequest, user = Depends(get_current_user)):
    """Bulk reorder exercises in a template"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify template belongs to user
    template_resp = user_client.table("workout_templates") \
        .select("*") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not template_resp.data:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Update all exercises atomically
    for item in reorder.exercises:
        user_client.table("workout_template_exercises") \
            .update({"order": item.order}) \
            .eq("id", item.exercise_id) \
            .eq("template_id", template_id) \
            .execute()
    
    # Fetch updated template
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("id", template_id) \
        .single() \
        .execute()
    
    return {"status": "success", "template": response.data}

@router.put("/{template_id}/exercises/{exercise_id}")
async def update_template_exercise(
    template_id: str, 
    exercise_id: str, 
    update: TemplateExerciseUpdate, 
    user = Depends(get_current_user)
):
    """Update a template exercise"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify template belongs to user
    template_resp = user_client.table("workout_templates") \
        .select("*") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not template_resp.data:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Verify exercise belongs to template
    exercise_resp = user_client.table("workout_template_exercises") \
        .select("*") \
        .eq("id", exercise_id) \
        .eq("template_id", template_id) \
        .single() \
        .execute()
    
    if not exercise_resp.data:
        raise HTTPException(status_code=404, detail="Template exercise not found")
    
    # Build update dict (only include non-None fields)
    update_data = {}
    update_dict = update.dict(exclude_unset=True)
    for k, v in update_dict.items():
        if v is not None:
            update_data[k] = v
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    # Update exercise
    user_client.table("workout_template_exercises") \
        .update(update_data) \
        .eq("id", exercise_id) \
        .execute()
    
    # Fetch updated template
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("id", template_id) \
        .single() \
        .execute()
    
    return {"status": "success", "template": response.data}

@router.delete("/{template_id}/exercises/{exercise_id}")
async def delete_template_exercise(template_id: str, exercise_id: str, user = Depends(get_current_user)):
    """Remove an exercise from a template and reorder remaining exercises"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify template belongs to user
    template_resp = user_client.table("workout_templates") \
        .select("*") \
        .eq("id", template_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not template_resp.data:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Get the order of the exercise being deleted
    exercise_resp = user_client.table("workout_template_exercises") \
        .select("order") \
        .eq("id", exercise_id) \
        .eq("template_id", template_id) \
        .single() \
        .execute()
    
    if not exercise_resp.data:
        raise HTTPException(status_code=404, detail="Template exercise not found")
    
    deleted_order = exercise_resp.data.get("order")
    
    # Delete the exercise
    user_client.table("workout_template_exercises") \
        .delete() \
        .eq("id", exercise_id) \
        .execute()
    
    # Reorder remaining exercises (decrement order for exercises after deleted one)
    if deleted_order is not None:
        remaining_exercises = user_client.table("workout_template_exercises") \
            .select("id, order") \
            .eq("template_id", template_id) \
            .gt("order", deleted_order) \
            .execute()
        
        for ex in (remaining_exercises.data or []):
            user_client.table("workout_template_exercises") \
                .update({"order": ex["order"] - 1}) \
                .eq("id", ex["id"]) \
                .execute()
    
    # Fetch updated template
    response = user_client.table("workout_templates") \
        .select("*, workout_template_exercises(*, exercises(*))") \
        .eq("id", template_id) \
        .single() \
        .execute()
    
    return {"status": "success", "template": response.data}