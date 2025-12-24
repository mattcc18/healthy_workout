# Backend Architecture

## Overview

The backend is built with FastAPI and uses Supabase as the database and authentication provider. The architecture follows a modular router-based structure with clear separation of concerns.

## Architecture Pattern

- **Framework**: FastAPI (async Python web framework)
- **Database**: Supabase (PostgreSQL with RLS)
- **Authentication**: JWT tokens via Supabase Auth
- **Pattern**: Router-based modular architecture

## Project Structure

```
backend/
├── main.py              # FastAPI app initialization
├── auth.py              # Authentication middleware and user management
├── database.py          # Supabase client configuration
├── models/
│   └── workout.py       # Pydantic models for request/response validation
└── routers/
    ├── auth.py          # Authentication endpoints
    ├── exercises.py     # Exercise management
    ├── templates.py     # Workout template management
    ├── workouts.py      # Active workout sessions
    ├── body_weights.py # Body weight tracking
    └── analytics.py    # Analytics and reporting
```

## Core Components

### 1. Application Entry Point (`main.py`)

**Responsibilities:**
- Initialize FastAPI application
- Configure CORS middleware
- Mount all router modules
- Health check endpoint

**Key Features:**
- CORS enabled for all origins (configure for production)
- Router prefix organization
- Automatic API documentation generation

### 2. Database Layer (`database.py`)

**Responsibilities:**
- Supabase client initialization
- User-specific client creation for RLS
- Environment variable management

**Key Functions:**
- `get_user_supabase_client(token)`: Creates authenticated Supabase client with user's JWT token for Row Level Security

**Configuration:**
- Reads `SUPABASE_URL` and `SUPABASE_ANON_KEY` from `.env`
- Uses service role client for admin operations
- Creates user-scoped clients for RLS-protected queries

### 3. Authentication (`auth.py`)

**Responsibilities:**
- JWT token validation
- User extraction from tokens
- Authentication dependency injection

**Key Components:**
- `get_current_user()`: FastAPI dependency that validates JWT and returns User object
- `User` class: Simple user object with ID, email, and token
- Token validation without signature verification (Supabase handles this)

**Security:**
- Bearer token authentication
- Token stored in User object for RLS operations
- Automatic 401 responses for invalid tokens

## API Routers

### 1. Authentication Router (`/auth`)

**Endpoints:**
- `POST /auth/signup` - User registration
- `POST /auth/login` - User login

**Features:**
- Supabase Auth integration
- Returns JWT access and refresh tokens
- Email/password authentication

### 2. Exercises Router (`/exercises`)

**Endpoints:**
- `GET /exercises` - Get all exercises (verified + user's custom)
- `POST /exercises` - Create custom exercise

**Features:**
- Returns verified exercises (shared across users)
- Returns user's custom exercises
- Exercise type and body part relationships
- Equipment type support

**Data Model:**
- Exercise name, type, equipment
- Body part associations
- Verification status

### 3. Templates Router (`/templates`)

**Endpoints:**
- `GET /templates` - List all user templates
- `GET /templates/{template_id}` - Get specific template
- `POST /templates` - Create new template
- `PUT /templates/{template_id}` - Update template name
- `DELETE /templates/{template_id}` - Delete template
- `POST /templates/{template_id}/exercises` - Add exercise to template
- `PUT /templates/{template_id}/exercises/{exercise_id}` - Update template exercise
- `DELETE /templates/{template_id}/exercises/{exercise_id}` - Remove exercise from template
- `PUT /templates/{template_id}/exercises/reorder` - Reorder exercises

**Features:**
- Template exercise ordering
- Default sets, reps, weight, rest time
- Cascading deletes
- Exercise reordering with automatic order adjustment

### 4. Workouts Router (`/workouts`)

**Endpoints:**
- `GET /workouts/active` - Get active workout session
- `POST /workouts/from-template/{template_id}` - Start workout from template
- `GET /workouts/history` - Get workout history (optional status filter)
- `GET /workouts/{workout_id}` - Get specific workout
- `POST /workouts/{session_id}/exercises` - Add exercise to active workout
- `PUT /workouts/{session_id}/sets/{set_id}` - Update workout set
- `POST /workouts/{session_id}/complete` - Complete workout session
- `POST /workouts` - Log completed workout (legacy)
- `DELETE /workouts/{session_id}` - Delete workout

**Features:**
- Active workout tracking
- Set-by-set progress tracking
- Workout completion with volume calculation
- History filtering by status
- Template-based workout creation

**Workout States:**
- `in_progress`: Active workout session
- `completed`: Finished workout

### 5. Body Weights Router (`/body-weights`)

**Endpoints:**
- `GET /body-weights` - Get all body weight entries
- `POST /body-weights` - Create body weight entry

**Features:**
- Weight tracking over time
- Timestamped entries
- Ordered by date (newest first)

### 6. Analytics Router (`/analytics`)

**Endpoints:**
- `GET /analytics/workout-volume` - Get workout volume analytics

**Query Parameters:**
- `start_date` (optional): ISO date string
- `end_date` (optional): ISO date string

**Features:**
- Total volume calculation (reps × weight)
- Workout count
- Per-workout volume breakdown
- Latest body weight inclusion
- Date range filtering

## Data Models

### Pydantic Models (`models/workout.py`)

**WorkoutSetSchema:**
- `exercise_id`: UUID
- `set_number`: Integer
- `reps`: Integer
- `weight`: Float
- `rest_time`: Optional integer

**WorkoutSessionSchema:**
- `template_id`: Optional UUID
- `notes`: Optional string
- `started_at`: Optional datetime
- `completed_at`: Optional datetime
- `sets`: List of WorkoutSetSchema

**UpdateSetSchema:**
- `weight`: Optional float
- `reps`: Optional integer
- `rest_time`: Optional integer
- `completed_at`: Optional ISO string

**Template Models:**
- `TemplateCreate`: Name + list of exercises
- `TemplateUpdate`: Optional name
- `TemplateExerciseCreate`: Exercise with defaults
- `TemplateExerciseUpdate`: Partial exercise update
- `ExerciseReorderRequest`: Bulk reorder operations

## Database Schema

See `supabase/DB_DESIGN.md` for complete schema. Key tables:

- `profiles` - User profiles
- `exercises` - Exercise definitions
- `workout_templates` - Workout templates
- `workout_template_exercises` - Template exercise mappings
- `workout_sessions` - Workout sessions
- `workout_sets` - Individual sets within workouts
- `body_weights` - Body weight entries
- `exercise_types` - Exercise type definitions
- `body_parts` - Body part definitions
- `exercise_body_parts` - Exercise-body part relationships

## Row Level Security (RLS)

All user data is protected by Supabase Row Level Security:

- **User Isolation**: Users can only access their own data
- **Token-based**: Uses JWT token from `Authorization: Bearer <token>` header
- **Automatic**: RLS policies enforce data isolation at database level
- **Client Creation**: `get_user_supabase_client()` creates authenticated clients

## Error Handling

**Standard HTTP Status Codes:**
- `200`: Success
- `400`: Bad request (validation errors)
- `401`: Unauthorized (invalid/missing token)
- `404`: Not found
- `500`: Internal server error

**Error Response Format:**
```json
{
  "detail": "Error message"
}
```

## API Documentation

FastAPI automatically generates interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## Best Practices

1. **Always use user-scoped clients** for RLS-protected operations
2. **Validate input** using Pydantic models
3. **Handle errors gracefully** with appropriate HTTP status codes
4. **Log errors** for debugging (print statements for now)
5. **Use async/await** for all database operations
6. **Return consistent response formats**

## Development Tips

1. **Test with Swagger UI**: Use `/docs` endpoint for interactive testing
2. **Check RLS**: Ensure user tokens are properly passed for RLS
3. **Database Queries**: Use Supabase query builder for type-safe queries
4. **Relations**: Use `.select()` with nested relations for efficient queries
5. **Error Debugging**: Check console logs for detailed error messages

## Future Improvements

- Add request/response logging middleware
- Implement rate limiting
- Add input validation middleware
- Implement refresh token rotation
- Add database connection pooling
- Add comprehensive error handling middleware
- Implement API versioning
- Add request ID tracking

