from fastapi import APIRouter, Depends, HTTPException, Query
from backend.database import supabase
from backend.auth import get_current_user
from typing import Optional
from dateutil import parser as date_parser

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/workout-volume")
async def get_workout_volume(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    user = Depends(get_current_user)
):
    """Get workout volume analytics"""
    try:
        # Use user's authenticated client for RLS
        user_client = user.get_supabase_client()
        
        # Build query for completed workouts (don't select total_volume - calculate it)
        query = user_client.table("workout_sessions") \
            .select("id, started_at") \
            .eq("user_id", user.id) \
            .eq("status", "completed")
        
        # Apply date filters if provided
        if start_date:
            try:
                start_dt = date_parser.isoparse(start_date)
                query = query.gte("started_at", start_dt.isoformat())
            except (ValueError, TypeError):
                raise HTTPException(status_code=400, detail="Invalid start_date format")
        
        if end_date:
            try:
                end_dt = date_parser.isoparse(end_date)
                query = query.lte("started_at", end_dt.isoformat())
            except (ValueError, TypeError):
                raise HTTPException(status_code=400, detail="Invalid end_date format")
        
        workouts_resp = query.order("started_at", desc=True).execute()
        workouts = workouts_resp.data or []
        workout_count = len(workouts)
        
        # Calculate total volume from workout sets
        total_volume = 0.0
        workout_volumes = []
        
        for workout in workouts:
            workout_id = workout["id"]
            # Get sets for this workout
            sets_resp = user_client.table("workout_sets") \
                .select("reps, weight") \
                .eq("session_id", workout_id) \
                .execute()
            
            workout_volume = 0.0
            for set_data in (sets_resp.data or []):
                reps = set_data.get("reps") or 0
                weight = set_data.get("weight") or 0.0
                workout_volume += reps * weight
            
            total_volume += workout_volume
            workout_volumes.append({
                "workout_id": workout_id,
                "workout_date": workout.get("started_at"),
                "volume": workout_volume
            })
        
        # Get latest body weight
        try:
            body_weight_resp = user_client.table("body_weights") \
                .select("weight_kg") \
                .eq("user_id", user.id) \
                .order("recorded_at", desc=True) \
                .limit(1) \
                .execute()
            
            latest_body_weight = None
            if body_weight_resp.data and len(body_weight_resp.data) > 0:
                latest_body_weight = body_weight_resp.data[0].get("weight_kg")
        except Exception as e:
            print(f"⚠️ Error fetching body weight: {str(e)}")
            latest_body_weight = None
        
        return {
            "total_volume": total_volume,
            "workout_count": workout_count,
            "workout_volumes": workout_volumes,
            "latest_body_weight": latest_body_weight
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error fetching workout volume: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error fetching workout volume: {str(e)}")

