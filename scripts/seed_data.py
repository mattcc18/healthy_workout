import sys
import os
# The same "fix" we used for ping_db.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import supabase

def seed_database():
    print("🌱 Starting database seed...")

    # 1. Seed Exercise Types
    exercise_types = [
        {"code": "weighted", "name": "Weighted Training", "use_body_weight": False},
        {"code": "bodyweight", "name": "Bodyweight", "use_body_weight": True},
        {"code": "cardio", "name": "Cardio", "use_body_weight": False}
    ]
    
    # Using upsert so you can run this script multiple times without errors
    supabase.table("exercise_types").upsert(exercise_types).execute()
    print("✅ Exercise Types seeded.")

    # 2. Seed Global Exercises (user_id is NULL for global)
    global_exercises = [
        {"name": "Bench Press (Barbell)", "exercise_type_code": "weighted", "equipment_type": "Barbell", "is_verified": True},
        {"name": "Squat (Barbell)", "exercise_type_code": "weighted", "equipment_type": "Barbell", "is_verified": True},
        {"name": "Deadlift (Barbell)", "exercise_type_code": "weighted", "equipment_type": "Barbell", "is_verified": True},
        {"name": "Overhead Press", "exercise_type_code": "weighted", "equipment_type": "Barbell", "is_verified": True},
        {"name": "Pull Up", "exercise_type_code": "bodyweight", "equipment_type": "Bodyweight", "is_verified": True},
        {"name": "Push Up", "exercise_type_code": "bodyweight", "equipment_type": "Bodyweight", "is_verified": True},
        {"name": "Dumbbell Bicep Curl", "exercise_type_code": "weighted", "equipment_type": "Dumbbell", "is_verified": True},
        {"name": "Lat Pulldown", "exercise_type_code": "weighted", "equipment_type": "Machine", "is_verified": True},
        {"name": "Leg Extension", "exercise_type_code": "weighted", "equipment_type": "Machine", "is_verified": True}
    ]

    supabase.table("exercises").upsert(global_exercises).execute()
    print("✅ Global Exercises seeded.")
    print("🚀 Seed complete! Your database is ready for testing.")

if __name__ == "__main__":
    seed_database()