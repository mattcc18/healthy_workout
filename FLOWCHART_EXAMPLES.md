# Flowchart Examples for API Design

## Exercise CRUD Flows

```mermaid
flowchart TB
    %% Create Exercise Form Flow
    subgraph Create["Create Exercise"]
        direction LR
        A3[User clicks create] --> B3[Show Form] --> C3[Enter details] --> SaveBtn[Click Save]
    end

    %% Add Exercise Flow
    subgraph Add["Add Exercise Flow"]
        direction LR
        SaveBtn --> B1{Validate} -->|Valid| C1[POST /exercises] --> E1[Backend] --> F1[Database] --> G1[Success] --> H1[Update UI]
        B1 -->|Invalid| D1[Error]
    end

    %% View Exercise Flow
    subgraph View["View Exercise Flow"]
        direction LR
        A2[View exercises] --> B2[GET /exercises] --> C2[Backend] --> D2[Database] --> E2[Return List] --> F2[Display UI]
    end

    %% Update Exercise Flow
    subgraph Update["Update Exercise Flow"]
        direction LR
        A4[Click edit] --> B4[GET /exercises/:id] --> C4[Load data] --> D4[Modify] --> E4[Click Save] --> F4{Validate} -->|Valid| G4[PUT /exercises/:id] --> I4[Backend] --> J4[Update DB] --> K4[Success] --> L4[Update UI]
        F4 -->|Invalid| H4[Error]
    end

    %% Delete Exercise Flow
    subgraph Delete["Delete Exercise Flow"]
        direction LR
        A5[Click delete] --> B5[Confirm] --> C5{Confirmed?} -->|Yes| D5[DELETE /exercises/:id] --> F5[Backend] --> G5[Delete DB] --> H5[Success] --> I5[Remove UI]
        C5 -->|No| E5[Cancel]
    end
```

## Workout Flows

### Start Workout from Template

```mermaid
flowchart TB
    subgraph Select["Select Template"]
        direction LR
        A1[User views templates] --> B1[User selects template] --> C1[Click Start Workout]
    end
    
    subgraph Create["Create Workout Session"]
        direction LR
        C1 --> D1[POST /workouts/from-template/:id] --> E1[Backend: Validate] --> F1[Fetch template exercises] --> G1[Create workout_sessions] --> H1[Create workout_exercises] --> I1[Create workout_sets with defaults] --> J1[Return workout data]
    end
    
    subgraph Display["Display Active Workout"]
        direction LR
        J1 --> K1[App receives data] --> L1[Show workout screen] --> M1[Display exercises & sets]
    end
```

### Log Set During Workout

```mermaid
flowchart TB
    subgraph Input["User Input"]
        direction LR
        A2[User taps set row] --> B2[Show set editor] --> C2[User enters reps/weight] --> D2[User clicks Save]
    end
    
    subgraph Update["Update Set"]
        direction LR
        D2 --> E2[PUT /sets/:id] --> F2[Backend: Validate] --> G2[Update workout_sets] --> H2[Mark completed_at] --> I2[Return updated set]
    end
    
    subgraph Refresh["Update UI"]
        direction LR
        I2 --> J2[Update local state] --> K2[Show checkmark] --> L2[Update progress]
    end
```

### Add Exercise to Active Workout

```mermaid
flowchart TB
    subgraph Select["Select Exercise"]
        direction LR
        A3[User clicks Add Exercise] --> B3[Show exercise picker] --> C3[User selects exercise] --> D3[Click Add]
    end
    
    subgraph Add["Add to Workout"]
        direction LR
        D3 --> E3[POST /workouts/:id/exercises] --> F3[Backend: Validate] --> G3[Create workout_exercises] --> H3[Create empty sets] --> I3[Return exercise data]
    end
    
    subgraph Display["Update UI"]
        direction LR
        I3 --> J3[Add to workout view] --> K3[Show new exercise]
    end
```

### Complete Workout

```mermaid
flowchart TB
    subgraph Action["User Action"]
        direction LR
        A4[User clicks Complete] --> B4[Show confirmation] --> C4{User confirms?} -->|Yes| D4[POST /workouts/:id/complete]
        C4 -->|No| E4[Cancel]
    end
    
    subgraph Process["Backend Processing"]
        direction LR
        D4 --> F4[Calculate duration] --> G4[Calculate total volume] --> H4[Update workout_sessions] --> I4[Set status = completed] --> J4[Return completed workout]
    end
    
    subgraph Finish["Finish Workout"]
        direction LR
        J4 --> K4[Clear active workout] --> L4[Show summary] --> M4[Navigate to history]
    end
```

### View Workout History

```mermaid
flowchart TB
    subgraph Load["Load History"]
        direction LR
        A5[User opens history] --> B5[GET /workouts?status=completed] --> C5[Backend: Fetch sessions] --> D5[Query workout_sessions] --> E5[Return list]
    end
    
    subgraph Display["Display History"]
        direction LR
        E5 --> F5[Show workout cards] --> G5[User taps workout] --> H5[GET /workouts/:id] --> I5[Load full details] --> J5[Show workout view]
    end
```

## Template Management Flows

### Create Template

```mermaid
flowchart TB
    subgraph Form["Create Template Form"]
        direction LR
        A6[User clicks Create Template] --> B6[Enter name & description] --> C6[Click Create]
    end
    
    subgraph Save["Save Template"]
        direction LR
        C6 --> D6[POST /templates] --> E6[Backend: Validate] --> F6[Create workout_templates] --> G6[Return template] --> H6[Show Add Exercises screen]
    end
```

### Add Exercises to Template

```mermaid
flowchart TB
    subgraph Select["Select Exercises"]
        direction LR
        A7[User on Add Exercises screen] --> B7[Search/browse exercises] --> C7[Select exercises] --> D7[Set defaults: sets/reps/weight/rest] --> E7[Click Done]
    end
    
    subgraph Save["Save to Template"]
        direction LR
        E7 --> F7[POST /templates/:id/exercises] --> G7[Backend: For each exercise] --> H7[Create workout_template_exercises] --> I7[Return success] --> J7[Template ready]
    end
```

### Update Template

```mermaid
flowchart TB
    subgraph Edit["Edit Template"]
        direction LR
        A8[User clicks edit template] --> B8[GET /templates/:id] --> C8[Load template data] --> D8[User modifies name/description] --> E8[Click Save]
    end
    
    subgraph Update["Update Template"]
        direction LR
        E8 --> F8[PUT /templates/:id] --> G8[Backend: Validate] --> H8[Update workout_templates] --> I8[Return updated template] --> J8[Update UI]
    end
```

### Delete Template

```mermaid
flowchart TB
    subgraph Confirm["Confirmation"]
        direction LR
        A9[User clicks delete] --> B9[Show confirmation] --> C9{User confirms?} -->|Yes| D9[DELETE /templates/:id]
        C9 -->|No| E9[Cancel]
    end
    
    subgraph Delete["Delete Template"]
        direction LR
        D9 --> F9[Backend: Verify ownership] --> G9[Delete workout_templates] --> H9[Cascade delete template_exercises] --> I9[Return success] --> J9[Remove from UI]
    end
```

## Analytics Flows

### Calculate Workout Volume

```mermaid
flowchart TB
    subgraph Request["Request Analytics"]
        direction LR
        A10[User views dashboard] --> B10[GET /analytics/workout-volume] --> C10[Backend: Get workouts] --> D10[For each workout] --> E10[Get all sets]
    end
    
    subgraph Calculate["Calculate Volume"]
        direction LR
        E10 --> F10[For each set] --> G10{Bodyweight exercise?} -->|Yes| H10[Use latest body_weight] --> I10[Calculate: reps × weight]
        G10 -->|No| I10
        I10 --> J10[Sum total volume] --> K10[Return analytics]
    end
    
    subgraph Display["Display Analytics"]
        direction LR
        K10 --> L10[Show charts/graphs] --> M10[Display total volume]
    end
```

## Example 1: Start Workout from Template (Detailed)

```
┌─────────────────────────────────────────────────────────────┐
│                    USER ACTION                              │
│  User taps "Start Workout" button on template card         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    iOS APP                                   │
│  - Get template ID from selected template                   │
│  - Get current user ID from auth token                       │
│  - Prepare request                                           │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ POST /workouts/from-template/:templateId
                       │ Headers: Authorization: Bearer <token>
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND API (FastAPI)                           │
│                                                              │
│  Step 1: Validate Request                                    │
│  ├─ Verify JWT token is valid                                │
│  ├─ Extract user_id from token                               │
│  └─ Verify template_id exists                                │
│                                                              │
│  Step 2: Fetch Template Data                                │
│  ├─ Query: SELECT * FROM workout_templates                  │
│  │         WHERE id = :template_id                           │
│  │         AND user_id = :user_id                            │
│  └─ If not found → Return 404 Error                          │
│                                                              │
│  Step 3: Fetch Template Exercises                           │
│  ├─ Query: SELECT * FROM workout_template_exercises         │
│  │         WHERE template_id = :template_id                  │
│  │         ORDER BY exercise_order                           │
│  └─ Join with exercises_library to get exercise details      │
│                                                              │
│  Step 4: Create Workout Session                             │
│  ├─ Generate UUID for session                               │
│  ├─ INSERT INTO workout_sessions                            │
│  │   (id, user_id, template_id, started_at, status)         │
│  │   VALUES (:id, :user_id, :template_id, NOW(), 'active')  │
│  └─ Get created session record                              │
│                                                              │
│  Step 5: Create Workout Exercises                            │
│  ├─ For each template_exercise:                             │
│  │   ├─ Generate UUID for workout_exercise                  │
│  │   ├─ INSERT INTO workout_exercises                       │
│  │   │   (id, session_id, exercise_id, exercise_order)      │
│  │   └─ Store workout_exercise_id for next step             │
│  └─                                                          │
│                                                              │
│  Step 6: Create Workout Sets                                │
│  ├─ For each workout_exercise:                              │
│  │   ├─ Get default_sets from template_exercise             │
│  │   ├─ For set_number 1 to default_sets:                   │
│  │   │   ├─ Generate UUID for set                          │
│  │   │   ├─ INSERT INTO workout_sets                         │
│  │   │   │   (id, exercise_id, set_number, reps,           │
│  │   │   │    weight_kg, rest_time_seconds)                 │
│  │   │   └─ Use defaults from template_exercise            │
│  │   └─                                                     │
│  └─                                                          │
│                                                              │
│  Step 7: Fetch Complete Workout Data                        │
│  ├─ Query workout_sessions with id                           │
│  ├─ Query workout_exercises for session                     │
│  ├─ Query workout_sets for each exercise                    │
│  └─ Join with exercises_library for exercise details        │
│                                                              │
│  Step 8: Format Response                                    │
│  ├─ Structure data as WorkoutSessionWithDetails             │
│  ├─ Include all exercises with their sets                   │
│  └─ Return JSON response                                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP 200 OK
                       │ Response: {
                       │   "success": true,
                       │   "data": {
                       │     "session": { ... },
                       │     "exercises": [ ... ],
                       │     "template": { ... }
                       │   }
                       │ }
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    iOS APP                                   │
│  - Receive workout data                                      │
│  - Store in ActiveWorkoutViewModel                           │
│  - Navigate to Active Workout screen                         │
│  - Display exercises and sets                                │
└─────────────────────────────────────────────────────────────┘
```

### Error Handling Paths

```
┌─────────────────────────────────────────────────────────────┐
│              ERROR SCENARIOS                                 │
│                                                              │
│  Error 1: Invalid Token                                      │
│  ├─ Return 401 Unauthorized                                  │
│  └─ App: Show login screen                                   │
│                                                              │
│  Error 2: Template Not Found                                 │
│  ├─ Return 404 Not Found                                     │
│  └─ App: Show error message                                 │
│                                                              │
│  Error 3: Template Has No Exercises                         │
│  ├─ Return 400 Bad Request                                   │
│  └─ App: Show "Template is empty" message                    │
│                                                              │
│  Error 4: Database Error                                     │
│  ├─ Return 500 Internal Server Error                         │
│  └─ App: Show generic error, retry option                   │
└─────────────────────────────────────────────────────────────┘
```

---

## Example 2: Log a Set During Workout

```
┌─────────────────────────────────────────────────────────────┐
│                    USER ACTION                              │
│  User taps on a set row to log reps/weight                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    iOS APP                                   │
│  - Show SetEditorView modal                                  │
│  - User enters reps and weight                               │
│  - User taps "Save"                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ PUT /sets/:setId
                       │ Body: {
                       │   "reps": 10,
                       │   "weightKg": 60.0,
                       │   "completed": true
                       │ }
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND API (FastAPI)                           │
│                                                              │
│  Step 1: Validate Request                                    │
│  ├─ Verify JWT token                                         │
│  ├─ Verify set exists                                        │
│  └─ Verify user owns the workout                             │
│                                                              │
│  Step 2: Get Set Data                                        │
│  ├─ Query: SELECT * FROM workout_sets                       │
│  │         WHERE id = :set_id                                │
│  ├─ Join to workout_exercises                                │
│  ├─ Join to workout_sessions                                 │
│  └─ Verify session.user_id matches token user_id            │
│                                                              │
│  Step 3: Validate Data                                       │
│  ├─ Check reps > 0 (if provided)                            │
│  ├─ Check weightKg > 0 (if provided)                        │
│  └─ If validation fails → Return 400                        │
│                                                              │
│  Step 4: Update Set                                          │
│  ├─ If completed = true:                                    │
│  │   └─ Set completed_at = NOW()                            │
│  ├─ UPDATE workout_sets SET                                 │
│  │   reps = :reps,                                          │
│  │   weight_kg = :weight_kg,                                │
│  │   completed_at = :completed_at,                           │
│  │   updated_at = NOW()                                     │
│  │   WHERE id = :set_id                                     │
│  └─                                                          │
│                                                              │
│  Step 5: Return Updated Set                                  │
│  ├─ Query updated set with all fields                       │
│  └─ Return JSON response                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP 200 OK
                       │ Response: {
                       │   "success": true,
                       │   "data": {
                       │     "id": "...",
                       │     "reps": 10,
                       │     "weightKg": 60.0,
                       │     "completedAt": "2025-01-01T10:00:00Z"
                       │   }
                       │ }
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    iOS APP                                   │
│  - Update set in local state                                 │
│  - Refresh workout view                                      │
│  - Show checkmark on completed set                           │
│  - Update progress indicator                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## Example 3: Complete Workout

```
┌─────────────────────────────────────────────────────────────┐
│                    USER ACTION                              │
│  User taps "Complete Workout" button                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    iOS APP                                   │
│  - Show confirmation dialog                                  │
│  - User confirms                                             │
│  - Get active workout session ID                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ POST /workouts/:workoutId/complete
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              BACKEND API (FastAPI)                           │
│                                                              │
│  Step 1: Validate Request                                    │
│  ├─ Verify JWT token                                         │
│  ├─ Verify workout exists                                    │
│  └─ Verify workout belongs to user                           │
│                                                              │
│  Step 2: Get Workout Data                                    │
│  ├─ Query workout_sessions                                  │
│  ├─ Get started_at timestamp                                │
│  └─ Verify status is 'active'                                │
│                                                              │
│  Step 3: Calculate Duration                                 │
│  ├─ duration_seconds = NOW() - started_at                   │
│  └─                                                          │
│                                                              │
│  Step 4: Calculate Total Volume                             │
│  ├─ Get all sets for workout                                │
│  ├─ For each set:                                           │
│  │   ├─ If exercise is bodyweight:                          │
│  │   │   └─ Get latest body_weight                          │
│  │   ├─ volume = reps × weight_kg                           │
│  │   └─ Add to total_volume                                  │
│  └─                                                          │
│                                                              │
│  Step 5: Update Workout Session                             │
│  ├─ UPDATE workout_sessions SET                             │
│  │   status = 'completed',                                  │
│  │   completed_at = NOW(),                                  │
│  │   duration_seconds = :duration,                          │
│  │   updated_at = NOW()                                     │
│  │   WHERE id = :workout_id                                 │
│  └─                                                          │
│                                                              │
│  Step 6: Return Completed Workout                           │
│  ├─ Query updated workout with all details                  │
│  └─ Return JSON response                                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP 200 OK
                       │ Response: {
                       │   "success": true,
                       │   "data": {
                       │     "id": "...",
                       │     "status": "completed",
                       │     "durationSeconds": 3600,
                       │     "totalVolume": 5000.0,
                       │     ...
                       │   }
                       │ }
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    iOS APP                                   │
│  - Clear active workout state                                │
│  - Show completion summary                                   │
│  - Navigate to workout history                               │
│  - Refresh dashboard stats                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## How to Use These Examples

1. **Copy the structure** - Use this format for your other flows
2. **Fill in the details** - Add your specific database queries and logic
3. **Identify endpoints** - Each flow shows what API endpoint you need
4. **Spot missing pieces** - See what data/operations you might have missed
5. **Plan error handling** - Think about what can go wrong at each step

## Key Patterns You'll See

1. **Always validate auth first** - Check JWT token
2. **Verify ownership** - Make sure user owns the resource
3. **Validate data** - Check inputs before database operations
4. **Handle errors** - Return appropriate HTTP status codes
5. **Return complete data** - Give the app everything it needs

## Next Steps

1. Draw these in Whimsical/Excalidraw
2. Add your specific database schema details
3. Identify any missing steps
4. Use them as a guide when building your FastAPI endpoints

