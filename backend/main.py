from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import workouts, templates, auth, exercises, body_weights, analytics

app = FastAPI(title="Healthy Workout API", redirect_slashes=False)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount your routers
app.include_router(auth.router)
app.include_router(exercises.router)
app.include_router(workouts.router)
app.include_router(templates.router)
app.include_router(body_weights.router)
app.include_router(analytics.router)

@app.get("/")
async def health_check():
    return {"status": "online", "version": "1.0.0"}