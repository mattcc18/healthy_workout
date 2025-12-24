from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# Sets within a workout
class WorkoutSetSchema(BaseModel):
    exercise_id: str
    set_number: int
    reps: int
    weight: float
    rest_time: Optional[int] = None

# A full workout session
class WorkoutSessionSchema(BaseModel):
    template_id: Optional[str] = None
    notes: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    sets: List[WorkoutSetSchema]

# Single set update
class UpdateSetSchema(BaseModel):
    weight: Optional[float] = None
    reps: Optional[int] = None
    rest_time: Optional[int] = None
    completed_at: Optional[str] = None  # ISO string format

# Template definitions
class TemplateExerciseCreate(BaseModel):
    exercise_id: str
    order: int
    default_sets: int
    default_reps: int
    default_weight: Optional[float] = None
    default_rest_time: Optional[int] = 60

class TemplateCreate(BaseModel):
    name: str
    exercises: List[TemplateExerciseCreate]

class TemplateUpdate(BaseModel):
    name: Optional[str] = None

class TemplateExerciseUpdate(BaseModel):
    exercise_id: Optional[str] = None
    order: Optional[int] = None
    default_sets: Optional[int] = None
    default_reps: Optional[int] = None
    default_weight: Optional[float] = None
    default_rest_time: Optional[int] = None

class ExerciseReorderItem(BaseModel):
    exercise_id: str
    order: int

class ExerciseReorderRequest(BaseModel):
    exercises: List[ExerciseReorderItem]

# Batch sync models
class WorkoutSetUpdateSchema(BaseModel):
    id: str
    reps: Optional[int] = None
    weight: Optional[float] = None
    rest_time: Optional[int] = None
    completed_at: Optional[str] = None  # ISO string format

class WorkoutSyncRequest(BaseModel):
    sets: List[WorkoutSetUpdateSchema]