from fastapi import APIRouter, Depends, HTTPException, Query
from backend.database import supabase
from backend.auth import get_current_user
from backend.models.workout import WorkoutSessionSchema, UpdateSetSchema, WorkoutSyncRequest
from dateutil import parser as date_parser
from datetime import datetime
from typing import Optional

router = APIRouter(prefix="/workouts", tags=["Workouts"])

@router.get("/active")
async def get_active_workout(user = Depends(get_current_user)):
    """Get the user's active (in-progress) workout"""
    response = supabase.table("workout_sessions") \
        .select("*, workout_sets(*, exercises(*))") \
        .eq("user_id", user.id) \
        .eq("status", "in_progress") \
        .order("started_at", desc=True) \
        .limit(1) \
        .execute()
    
    if response.data and len(response.data) > 0:
        return {"workout": response.data[0]}
    return {"workout": None}

@router.post("/from-template/{template_id}")
async def start_workout_from_template(template_id: str, user = Depends(get_current_user)):
    """Start a new workout from a template"""
    try:
        # Use user's authenticated client for RLS
        user_client = user.get_supabase_client()
        
        # Get template with exercises (don't use .single() to avoid error if not found)
        template_resp = user_client.table("workout_templates") \
            .select("*, workout_template_exercises(*, exercises(*))") \
            .eq("id", template_id) \
            .eq("user_id", user.id) \
            .execute()
        
        if not template_resp.data or len(template_resp.data) == 0:
            raise HTTPException(status_code=404, detail=f"Template not found: {template_id}")
        
        template = template_resp.data[0]  # Get first result
        
        # Create workout session
        session_dict = {
            "user_id": user.id,
            "template_id": template_id,
            "status": "in_progress",
            "started_at": datetime.utcnow().isoformat()
        }
        session_resp = user_client.table("workout_sessions").insert(session_dict).execute()
        
        if not session_resp.data or len(session_resp.data) == 0:
            raise HTTPException(status_code=500, detail="Failed to create workout session")
        
        session_id = session_resp.data[0]['id']
        
        # Create sets for each exercise in template
        sets_to_insert = []
        template_exercises = template.get('workout_template_exercises', [])
        
        if not template_exercises:
            print(f"⚠️ Template {template_id} has no exercises")
        
        for template_exercise in template_exercises:
            exercise_id = template_exercise.get('exercise_id')
            if not exercise_id:
                print(f"⚠️ Template exercise missing exercise_id: {template_exercise}")
                continue
                
            default_sets = template_exercise.get('default_sets', 3)
            
            for set_num in range(1, default_sets + 1):
                sets_to_insert.append({
                    "session_id": session_id,
                    "exercise_id": exercise_id,
                    "set_number": set_num,
                    "reps": template_exercise.get('default_reps'),
                    "weight": template_exercise.get('default_weight'),
                    "rest_time": template_exercise.get('default_rest_time')
                })
        
        if sets_to_insert:
            try:
                user_client.table("workout_sets").insert(sets_to_insert).execute()
            except Exception as e:
                print(f"❌ Error inserting sets: {str(e)}")
                # Continue anyway - workout session is created
        
        # Fetch the complete workout with all relations (don't use .single() to avoid error)
        workout_resp = user_client.table("workout_sessions") \
            .select("*, workout_sets(*, exercises(*))") \
            .eq("id", session_id) \
            .execute()
        
        if not workout_resp.data or len(workout_resp.data) == 0:
            raise HTTPException(status_code=500, detail="Failed to fetch created workout")
        
        return {"status": "success", "workout": workout_resp.data[0]}
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error starting workout from template: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Error starting workout: {str(e)}")

@router.get("/history")
async def get_history(status: Optional[str] = Query(None), user = Depends(get_current_user)):
    """Get workout history, optionally filtered by status"""
    try:
        # Use user's authenticated client for RLS
        user_client = user.get_supabase_client()
        
        # Select all fields except total_volume (calculate it from sets)
        query = user_client.table("workout_sessions") \
            .select("*, workout_sets(*, exercises(*))") \
            .eq("user_id", user.id)
        
        if status:
            query = query.eq("status", status)
        
        response = query.order("started_at", desc=True).execute()
        
        # Calculate total_volume for each workout
        workouts = response.data or []
        for workout in workouts:
            workout_id = workout.get("id")
            if workout_id:
                # Calculate volume from sets
                sets = workout.get("workout_sets", [])
                total_volume = sum(
                    (s.get("reps") or 0) * (s.get("weight") or 0.0)
                    for s in sets
                )
                workout["total_volume"] = total_volume
        
        return {"history": workouts}
    except Exception as e:
        print(f"❌ Error fetching workout history: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error fetching workout history: {str(e)}")

@router.get("/{workout_id}")
async def get_workout(workout_id: str, user = Depends(get_current_user)):
    """Get a specific workout by ID"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    response = user_client.table("workout_sessions") \
        .select("*, workout_sets(*, exercises(*))") \
        .eq("id", workout_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not response.data:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    return {"status": "success", "workout": response.data}

@router.post("/{session_id}/exercises")
async def add_exercise_to_workout(session_id: str, body: dict, user = Depends(get_current_user)):
    """Add an exercise to an active workout"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify workout belongs to user and is active
    workout_resp = user_client.table("workout_sessions") \
        .select("*") \
        .eq("id", session_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not workout_resp.data:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    if workout_resp.data.get("status") != "in_progress":
        raise HTTPException(status_code=400, detail="Can only add exercises to active workouts")
    
    # Get exercise_id and default_sets from request body
    exercise_id = body.get("exercise_id")
    default_sets = body.get("default_sets", 3)
    
    if not exercise_id:
        raise HTTPException(status_code=400, detail="exercise_id is required")
    
    # Create sets for the exercise
    sets_to_insert = []
    for set_num in range(1, default_sets + 1):
        sets_to_insert.append({
            "session_id": session_id,
            "exercise_id": exercise_id,
            "set_number": set_num
        })
    
    user_client.table("workout_sets").insert(sets_to_insert).execute()
    
    # Return updated sets
    sets_resp = user_client.table("workout_sets") \
        .select("*, exercises(*)") \
        .eq("session_id", session_id) \
        .eq("exercise_id", exercise_id) \
        .execute()
    
    return {"status": "success", "sets": sets_resp.data}

@router.put("/{session_id}/sets/{set_id}")
async def update_workout_set(session_id: str, set_id: str, update: UpdateSetSchema, user = Depends(get_current_user)):
    """Update a workout set"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify workout belongs to user
    workout_resp = user_client.table("workout_sessions") \
        .select("*") \
        .eq("id", session_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not workout_resp.data:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    # Build update dict
    update_data = {}
    data_dict = update.dict(exclude_unset=True)
    
    for k, v in data_dict.items():
        if v is not None:
            # Handle datetime - convert to ISO string for Supabase
            if k == "completed_at":
                if isinstance(v, datetime):
                    update_data[k] = v.isoformat()
                elif isinstance(v, str):
                    try:
                        date_parser.isoparse(v)
                        update_data[k] = v
                    except (ValueError, TypeError):
                        raise HTTPException(status_code=400, detail=f"Invalid date format for {k}: {v}")
            # Ensure weight is float
            elif k == "weight":
                try:
                    update_data[k] = float(v)
                except (ValueError, TypeError):
                    raise HTTPException(status_code=400, detail=f"Invalid weight value: {v}")
            else:
                update_data[k] = v
    
    # If completed_at is being set, use current time
    if "completed_at" not in update_data and (update.reps is not None or update.weight is not None):
        update_data["completed_at"] = datetime.utcnow().isoformat()
    
    # Update the set (can't chain select after update)
    update_response = user_client.table("workout_sets") \
        .update(update_data) \
        .eq("id", set_id) \
        .eq("session_id", session_id) \
        .execute()
    
    if not update_response.data:
        raise HTTPException(status_code=404, detail="Set not found")
    
    # Fetch the updated set with relations
    fetch_response = user_client.table("workout_sets") \
        .select("*, exercises(*)") \
        .eq("id", set_id) \
        .eq("session_id", session_id) \
        .single() \
        .execute()
    
    if not fetch_response.data:
        raise HTTPException(status_code=404, detail="Set not found after update")
    
    return {"status": "success", "set": fetch_response.data}

@router.put("/{session_id}/sync")
async def sync_workout_batch(session_id: str, sync_request: WorkoutSyncRequest, user = Depends(get_current_user)):
    """Batch sync all sets for a workout session"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify workout belongs to user (don't use .single() to avoid error on 0 rows)
    workout_resp = user_client.table("workout_sessions") \
        .select("*") \
        .eq("id", session_id) \
        .eq("user_id", user.id) \
        .execute()
    
    if not workout_resp.data or len(workout_resp.data) == 0:
        raise HTTPException(
            status_code=404, 
            detail="Workout not found. The workout may not have been created on the server yet. Please ensure the workout is created before syncing sets."
        )
    
    # Update all sets in batch
    for set_update in sync_request.sets:
        update_data = {}
        
        if set_update.reps is not None:
            update_data["reps"] = set_update.reps
        if set_update.weight is not None:
            try:
                update_data["weight"] = float(set_update.weight)
            except (ValueError, TypeError):
                raise HTTPException(status_code=400, detail=f"Invalid weight value: {set_update.weight}")
        if set_update.rest_time is not None:
            update_data["rest_time"] = set_update.rest_time
        if set_update.completed_at is not None:
            # Validate ISO format
            try:
                date_parser.isoparse(set_update.completed_at)
                update_data["completed_at"] = set_update.completed_at
            except (ValueError, TypeError):
                raise HTTPException(status_code=400, detail=f"Invalid date format for completed_at: {set_update.completed_at}")
        
        # Only update if there's data to update
        if update_data:
            # If reps or weight are being set but completed_at isn't, set it to current time
            if "completed_at" not in update_data and (set_update.reps is not None or set_update.weight is not None):
                update_data["completed_at"] = datetime.utcnow().isoformat()
            
            # Update the set
            user_client.table("workout_sets") \
                .update(update_data) \
                .eq("id", set_update.id) \
                .eq("session_id", session_id) \
                .execute()
    
    # Fetch the complete workout with all relations after updates
    fetch_response = user_client.table("workout_sessions") \
        .select("*, workout_sets(*, exercises(*))") \
        .eq("id", session_id) \
        .single() \
        .execute()
    
    if not fetch_response.data:
        raise HTTPException(status_code=500, detail="Failed to fetch synced workout")
    
    workout = fetch_response.data
    # Calculate total_volume from sets (not stored in DB)
    sets = workout.get("workout_sets", [])
    total_volume = sum(
        (s.get("reps") or 0) * (s.get("weight") or 0.0)
        for s in sets
    )
    workout["total_volume"] = total_volume
    
    return {"status": "success", "workout": workout}

@router.post("/{session_id}/complete")
async def complete_workout(session_id: str, user = Depends(get_current_user)):
    """Complete a workout session"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    # Verify workout belongs to user and get all sets
    workout_resp = user_client.table("workout_sessions") \
        .select("*, workout_sets(*)") \
        .eq("id", session_id) \
        .eq("user_id", user.id) \
        .single() \
        .execute()
    
    if not workout_resp.data:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    # Check if workout is already completed
    if workout_resp.data.get("status") == "completed":
        raise HTTPException(status_code=400, detail="Workout is already completed")
    
    # Get all sets for the workout
    sets = workout_resp.data.get("workout_sets", [])
    
    # Calculate total volume from sets (only count sets with both reps and weight)
    completed_at = datetime.utcnow()
    total_volume = 0.0
    for set_data in sets:
        reps = set_data.get("reps")
        weight = set_data.get("weight")
        # Only add to volume if both reps and weight are present
        if reps is not None and weight is not None:
            total_volume += reps * weight
    
    # Update workout (don't include total_volume or duration_seconds - columns don't exist in DB)
    update_data = {
        "status": "completed",
        "completed_at": completed_at.isoformat()
    }
    
    # Update the workout (can't chain select after update in Supabase)
    update_response = user_client.table("workout_sessions") \
        .update(update_data) \
        .eq("id", session_id) \
        .execute()
    
    if not update_response.data or len(update_response.data) == 0:
        raise HTTPException(status_code=500, detail="Failed to update workout")
    
    # Fetch the complete workout with all relations after update
    fetch_response = user_client.table("workout_sessions") \
        .select("*, workout_sets(*, exercises(*))") \
        .eq("id", session_id) \
        .single() \
        .execute()
    
    if not fetch_response.data:
        raise HTTPException(status_code=500, detail="Failed to fetch completed workout")
    
    workout = fetch_response.data
    # Add calculated total_volume to response (not stored in DB)
    workout["total_volume"] = total_volume
    
    return {"status": "success", "workout": workout}

@router.post("/")
async def log_workout(data: WorkoutSessionSchema, user = Depends(get_current_user)):
    """Log a completed workout (legacy endpoint)"""
    # Use user's authenticated client for RLS
    user_client = user.get_supabase_client()
    
    session_dict = {
        "user_id": user.id,
        "template_id": data.template_id if data.template_id != "string" else None,
        "notes": data.notes,
        "status": "completed"
    }
    session_resp = user_client.table("workout_sessions").insert(session_dict).execute()
    session_id = session_resp.data[0]['id']

    sets_to_insert = [{**s.dict(), "session_id": session_id} for s in data.sets]
    user_client.table("workout_sets").insert(sets_to_insert).execute()
    
    return {"status": "success", "session_id": session_id}

@router.delete("/{session_id}")
async def delete_workout(session_id: str, user = Depends(get_current_user)):
    """Delete a workout"""
    supabase.table("workout_sessions").delete().eq("id", session_id).eq("user_id", user.id).execute()
    return {"message": "Deleted"}
