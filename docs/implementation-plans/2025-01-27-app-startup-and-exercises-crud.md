# PRD: App Startup Performance and Exercises CRUD

**Date**: 2025-01-27  
**Type**: Performance Enhancement + Feature Addition  
**Status**: Draft

## Summary

Improve app startup performance by showing loading screen immediately and loading from cache first, fix summary widgets showing 0 before updating, and add create/edit/delete functionality for exercises with body part filtering.

## Reference Architecture

- **Frontend**: `docs/IOS_ARCHITECTURE.md` - iOS SwiftUI MVVM architecture
- **Backend**: `docs/BACKEND_ARCHITECTURE.md` - FastAPI with Supabase
- **Project Overview**: `docs/PROJECT_OVERVIEW.md` - Tech stack and deployment

## Step 1: Core Areas to Explore

### Investigation

1. **Current Startup Behavior**: Verify what causes 20-second delay
   - **FINDING**: `ContentView` shows `MainTabView` immediately but no loading screen
   - **FINDING**: `WorkoutStore.init()` loads cached exercises in background Task (line 35-38)
   - **FINDING**: `SummaryView` loads data in `.task` modifier (line 71-76)
   - **FINDING**: Multiple ViewModels may be loading data synchronously on first launch
   - **LOCATION**: `ios/healthy/healthy/Views/ContentView.swift`, `ios/healthy/healthy/healthyApp.swift`
   - **ISSUE**: No loading screen shown, app appears frozen during initial data load

2. **Summary Widget Display Issue**: Verify why widgets show 0
   - **FINDING**: `SummaryViewModel` initializes with `totalVolume: Double = 0` and `workoutCount: Int = 0` (line 14-15)
   - **FINDING**: Cached data loads asynchronously (line 48-72)
   - **FINDING**: UI shows initial values (0) before cache loads
   - **LOCATION**: `ios/healthy/healthy/ViewModels/SummaryViewModel.swift:14-15`
   - **ISSUE**: No loading state shown, widgets display 0 until data loads

3. **Exercises CRUD Functionality**: Check current implementation
   - **FINDING**: `NetworkManager.createExercise()` exists (line 210)
   - **FINDING**: `WorkoutStore.createExercise()` exists (line 95-97)
   - **FINDING**: Backend `POST /exercises` endpoint exists (line 36-62 in `exercises.py`)
   - **FINDING**: No UI for create/edit/delete in `ExercisesView`
   - **LOCATION**: `ios/healthy/healthy/Views/ExercisesView.swift`, `backend/routers/exercises.py`
   - **GAP**: Missing UI for exercise management, no edit/delete endpoints

4. **Body Part Filter**: Verify current implementation
   - **FINDING**: Filter already exists in `ExercisesView` (line 18-43)
   - **FINDING**: `ExercisesViewModel.setBodyPartFilter()` exists (line 91-94)
   - **LOCATION**: `ios/healthy/healthy/Views/ExercisesView.swift:18-43`
   - **STATUS**: Already implemented, may need verification

### Expected Behavior

#### User Stories

```gherkin
Scenario: App startup with loading screen
  Given the app is launched for the first time
  When the app starts
  Then a loading screen appears immediately (<100ms)
  And cached data loads from local storage
  And the main UI appears with cached data
  And fresh data syncs in the background
  And the UI updates when fresh data arrives

Scenario: Summary widgets show loading state
  Given the user opens the Summary tab
  When summary data is loading
  Then widgets show loading indicators instead of 0
  And widgets update to correct values when data loads
  And cached data displays immediately if available

Scenario: User creates exercise
  Given the user is viewing the Exercises tab
  When the user taps "Create Exercise"
  Then an exercise creation form appears
  And the user can enter name, type, and equipment
  And the user can select body parts
  When the user saves the exercise
  Then the exercise appears in the list immediately
  And the exercise is saved to the server in the background

Scenario: User edits exercise
  Given the user is viewing an exercise in the list
  When the user taps to edit the exercise
  Then an edit form appears with current values
  And the user can modify name, type, equipment, and body parts
  When the user saves changes
  Then the exercise updates in the list immediately
  And changes sync to the server in the background

Scenario: User deletes exercise
  Given the user is viewing an exercise in the list
  When the user swipes to delete or taps delete
  Then a confirmation dialog appears
  When the user confirms deletion
  Then the exercise is removed from the list immediately
  And deletion syncs to the server in the background
  And the exercise is removed from cache

Scenario: User filters exercises by body part
  Given the user is viewing the Exercises tab
  When the user selects a body part filter
  Then only exercises for that body part are shown
  And the filter persists when switching tabs
  And the filter can be cleared to show all exercises
```

#### Screen Behaviors

```gherkin
Scenario: Loading screen display
  Given the app is starting
  When ContentView appears
  Then a loading screen shows immediately
  And the loading screen displays app branding/logo
  And the loading screen shows progress indicator
  And the main UI appears when ready (<2 seconds for cached data)

Scenario: Summary widget loading states
  Given the Summary tab is visible
  When data is loading
  Then widgets show skeleton/loading placeholders
  And widgets don't show 0 or empty values
  And widgets update smoothly when data arrives

Scenario: Exercise creation form
  Given the user taps "Create Exercise"
  When the form appears
  Then name field is focused and ready for input
  And type and equipment dropdowns are available
  And body part selection is available
  And save button is disabled until name is entered
  And cancel button dismisses the form
```

#### Technical Validation

```gherkin
Scenario: Fast initial render
  Given the app launches
  When the app starts
  Then ContentView renders in <100ms
  And loading screen appears immediately
  And cached data loads synchronously from UserDefaults
  And main UI appears with cached data in <500ms
  And background sync doesn't block UI

Scenario: Optimistic exercise updates
  Given a user action on an exercise
  When the action is performed
  Then the UI updates immediately
  And the API call executes in background
  And errors are handled gracefully
```

### Core Functionality

1. **Loading Screen**: Show immediately on app startup, display while loading cached data
2. **Summary Loading States**: Show loading indicators instead of 0 values
3. **Exercise Creation**: Form with name, type, equipment, body parts
4. **Exercise Editing**: Edit form with current values, update optimistically
5. **Exercise Deletion**: Swipe-to-delete or delete button with confirmation
6. **Body Part Filter**: Already exists, verify it works correctly

### Scope/Boundaries

**In Scope:**
- Loading screen on app startup
- Summary widget loading states
- Exercise create/edit/delete UI
- Body part filter verification
- Optimistic updates for exercise operations

**Out of Scope:**
- Backend edit/delete endpoints (need to be created)
- Exercise type management UI
- Body part management UI
- Bulk exercise operations

### File Requirements

**iOS Files to Modify:**
- `ios/healthy/healthy/healthyApp.swift` - Add loading screen
- `ios/healthy/healthy/Views/ContentView.swift` - Show loading state
- `ios/healthy/healthy/Views/SummaryView.swift` - Add loading states to widgets
- `ios/healthy/healthy/ViewModels/SummaryViewModel.swift` - Add loading state management
- `ios/healthy/healthy/Views/ExercisesView.swift` - Add create/edit/delete UI
- `ios/healthy/healthy/ViewModels/ExercisesViewModel.swift` - Add CRUD methods

**Backend Files to Create/Modify:**
- `backend/routers/exercises.py` - Add PUT and DELETE endpoints

**New Files:**
- `ios/healthy/healthy/Views/LoadingView.swift` - Loading screen component
- `ios/healthy/healthy/Views/ExerciseEditorView.swift` - Exercise create/edit form

### Data Schema

**No database schema changes required.** Existing tables support all operations.

**Local Storage Changes:**
- Ensure exercise cache updates optimistically
- Track exercise sync status

### Design/UI

**UI Changes Required:**
- Loading screen with app branding
- Summary widget skeleton/loading states
- Exercise creation form
- Exercise edit form
- Delete confirmation dialog
- Swipe-to-delete on exercise rows

**Loading States:**
- App startup: Full-screen loading view
- Summary widgets: Skeleton placeholders or progress indicators
- Exercise operations: Optimistic updates with background sync

### State/Interactions

**State Management Pattern:**
- Continue using `@Published` properties in ViewModels
- Add loading states for initial data load
- Use optimistic updates for exercise CRUD operations
- Track sync status for exercise operations

## Step 2: Design Clarity Check

**⚠️ TRIGGER**: New screens and major UI changes required

### Screen Design Checklist

1. **Screen Purpose**: ✅ Clear
   - Loading screen: Show progress while app initializes
   - Exercise editor: Create or edit exercise details
   - Summary widgets: Display workout statistics with loading states

2. **Input → Output Mapping**: ✅ Clear
   - Loading screen: App launch → Loading view → Main UI
   - Exercise form: User input → Optimistic update → Background sync
   - Summary widgets: Data load → Loading state → Data display

3. **Key Actions Hierarchy**: ✅ Clear
   - Exercise list: View (primary) → Create (secondary) → Edit/Delete (tertiary)
   - Exercise form: Save (primary) → Cancel (secondary)

4. **Layout Skeleton**: ✅ Clear
   - Loading screen: Logo + Progress indicator
   - Exercise form: Name field → Type dropdown → Equipment dropdown → Body parts → Save/Cancel
   - Summary widgets: Card layout with loading placeholders

5. **Visual Chunks**: ✅ Clear
   - Loading screen: Single centered content area
   - Exercise form: Grouped sections for different fields
   - Summary widgets: Individual cards with consistent styling

6. **Behavior Clarity**: ✅ Clear - Gherkin scenarios defined above

**✅ GATE**: Design clarity check passed.

## Step 3: Implementation Plan

### Goals

1. **Fast App Startup**: Show loading screen immediately, load from cache first
2. **Better Loading States**: Show loading indicators instead of 0 values
3. **Exercise Management**: Full CRUD functionality for exercises
4. **Improved UX**: Optimistic updates, smooth transitions

### User Stories

See Step 1 "Expected Behavior" section above for complete Gherkin scenarios.

### Functional Requirements

1. **FR-1: App Startup Loading Screen**
   - Show loading screen immediately on app launch (<100ms)
   - Load cached data synchronously from UserDefaults
   - Display main UI with cached data
   - Sync fresh data in background
   - Show loading screen for max 2 seconds if no cache

2. **FR-2: Summary Widget Loading States**
   - Show loading indicators/skeletons instead of 0
   - Display cached data immediately if available
   - Update widgets smoothly when fresh data arrives
   - Handle empty states gracefully

3. **FR-3: Exercise Creation**
   - Add "Create Exercise" button to ExercisesView
   - Show exercise creation form
   - Allow input of name, type, equipment, body parts
   - Save optimistically, sync in background
   - Show exercise in list immediately

4. **FR-4: Exercise Editing**
   - Add edit action to exercise rows
   - Show edit form with current values
   - Allow modification of all fields
   - Update optimistically, sync in background

5. **FR-5: Exercise Deletion**
   - Add swipe-to-delete on exercise rows
   - Show confirmation dialog
   - Delete optimistically, sync in background
   - Remove from cache on success

6. **FR-6: Body Part Filter Verification**
   - Verify filter works correctly
   - Ensure filter persists appropriately
   - Test with various body parts

### Non-Goals

- Exercise type management UI
- Body part management UI
- Bulk exercise operations
- Exercise templates or presets
- Exercise search functionality (beyond body part filter)

### Success Metrics

1. **App Startup**: Loading screen appears in <100ms, main UI in <500ms with cache
2. **Summary Widgets**: No 0 values shown, loading states visible
3. **Exercise CRUD**: All operations complete in <100ms UI response
4. **User Experience**: Smooth transitions, no blocking operations

### Affected Files

**iOS:**
- `ios/healthy/healthy/healthyApp.swift` (MODIFY - add loading screen)
- `ios/healthy/healthy/Views/ContentView.swift` (MODIFY - show loading state)
- `ios/healthy/healthy/Views/SummaryView.swift` (MODIFY - add loading states)
- `ios/healthy/healthy/ViewModels/SummaryViewModel.swift` (MODIFY - loading state management)
- `ios/healthy/healthy/Views/ExercisesView.swift` (MODIFY - add CRUD UI)
- `ios/healthy/healthy/ViewModels/ExercisesViewModel.swift` (MODIFY - add CRUD methods)
- `ios/healthy/healthy/Network/NetworkManager.swift` (MODIFY - add edit/delete methods)

**Backend:**
- `backend/routers/exercises.py` (MODIFY - add PUT and DELETE endpoints)

**New Files:**
- `ios/healthy/healthy/Views/LoadingView.swift` (CREATE - loading screen)
- `ios/healthy/healthy/Views/ExerciseEditorView.swift` (CREATE - exercise form)

### 🔍 Implementation Assumptions

#### Backend Assumptions (MUST AUDIT)

- **API Endpoint**: `POST /exercises` exists (CERTAIN - line 36 in `exercises.py`)
- **API Endpoint**: `PUT /exercises/{id}` does NOT exist (UNCERTAIN - need to verify)
- **API Endpoint**: `DELETE /exercises/{id}` does NOT exist (UNCERTAIN - need to verify)
- **Response Format**: Exercise endpoints return `{"status": "success", "exercise": {...}}` (CERTAIN - line 62)
- **Database Table**: `exercises` table exists (CERTAIN - verified in DB_DESIGN.md)
- **Database Field**: `exercises.user_id` exists for user-scoped exercises (CERTAIN - verified)
- **RLS Policy**: User can only edit/delete their own exercises (ASSUMED - need to verify)

#### Frontend Assumptions (MUST AUDIT)

- **Property**: `ExercisesViewModel.exercises` (@Published) (CERTAIN - line 13)
- **Property**: `ExercisesViewModel.isLoading` (@Published) (CERTAIN - line 16)
- **Method**: `ExercisesViewModel.loadExercises()` exists (CERTAIN - line 38)
- **Method**: `NetworkManager.createExercise()` exists (CERTAIN - line 210)
- **Method**: `NetworkManager.updateExercise()` does NOT exist (UNCERTAIN - need to verify)
- **Method**: `NetworkManager.deleteExercise()` does NOT exist (UNCERTAIN - need to verify)
- **Cache**: `ExerciseCache` exists for local storage (CERTAIN - verified)
- **View**: `ExercisesView` uses `@StateObject` for ViewModel (CERTAIN - line 11)

#### Database Schema Assumptions (MUST AUDIT)

- **Table**: `exercises` exists (CERTAIN - verified in DB_DESIGN.md)
- **Table**: `exercise_body_parts` exists (CERTAIN - verified)
- **Table**: `body_parts` exists (CERTAIN - verified)
- **Column**: `exercises.user_id` exists (CERTAIN - verified)
- **Column**: `exercises.is_verified` exists (CERTAIN - verified)
- **Relationship**: `exercise_body_parts.exercise_id → exercises.id` (CERTAIN - verified)

### Git Strategy

**Branch**: `feature/app-startup-and-exercises-crud`

**Commit Checkpoints:**

1. **Phase 1: Add Loading Screen**
   - `git commit -m "feat(ios): add loading screen for app startup"`
   - Create `LoadingView.swift`
   - Update `healthyApp.swift` to show loading screen
   - Load cached data synchronously

2. **Phase 2: Fix Summary Widget Loading States**
   - `git commit -m "fix(ios): add loading states to summary widgets"`
   - Update `SummaryViewModel` with loading state
   - Update `SummaryView` to show loading indicators
   - Prevent showing 0 values during load

3. **Phase 3: Add Exercise Edit/Delete Backend Endpoints**
   - `git commit -m "feat(backend): add exercise edit and delete endpoints"`
   - Add `PUT /exercises/{id}` endpoint
   - Add `DELETE /exercises/{id}` endpoint
   - Verify RLS policies

4. **Phase 4: Add Exercise CRUD UI**
   - `git commit -m "feat(ios): add exercise create/edit/delete UI"`
   - Create `ExerciseEditorView.swift`
   - Update `ExercisesView` with CRUD actions
   - Update `ExercisesViewModel` with CRUD methods
   - Add optimistic updates

5. **Phase 5: Verify Body Part Filter**
   - `git commit -m "test(ios): verify body part filter functionality"`
   - Test filter with various body parts
   - Ensure filter works correctly
   - Fix any issues found

### QA Strategy

#### LLM Self-Test

1. **Startup Performance Verification**
   - Verify loading screen appears immediately
   - Verify cached data loads synchronously
   - Verify main UI appears quickly with cache
   - Verify background sync doesn't block

2. **Summary Widget Verification**
   - Verify no 0 values shown during load
   - Verify loading indicators appear
   - Verify smooth updates when data arrives

3. **Exercise CRUD Verification**
   - Verify create/edit/delete operations work
   - Verify optimistic updates
   - Verify background sync
   - Verify error handling

#### Manual User Verification

1. **Startup Test**
   - Launch app (first time, no cache)
   - Verify loading screen appears immediately
   - Verify main UI appears within 2 seconds
   - Launch app (with cache)
   - Verify main UI appears immediately with cached data

2. **Summary Widget Test**
   - Open Summary tab
   - Verify widgets show loading states, not 0
   - Verify widgets update when data loads

3. **Exercise CRUD Test**
   - Create new exercise
   - Verify appears immediately in list
   - Edit exercise
   - Verify updates immediately
   - Delete exercise
   - Verify removal immediately
   - Verify all operations sync to server

4. **Body Part Filter Test**
   - Select different body parts
   - Verify filter works correctly
   - Clear filter
   - Verify all exercises shown

## Implementation Notes

### Key Changes Required

1. **Loading Screen**
   - Create `LoadingView` with app branding
   - Show immediately in `healthyApp`
   - Load cached data synchronously
   - Transition to main UI when ready

2. **Summary Loading States**
   - Add `@Published var isLoadingWidgets: Bool` to ViewModel
   - Show skeleton/loading placeholders
   - Don't show 0 values during load

3. **Exercise CRUD**
   - Create exercise editor form
   - Add edit/delete actions to exercise rows
   - Implement optimistic updates
   - Add backend endpoints for edit/delete

### Migration Path

**No data migration needed.** Changes are UI and performance improvements.

### Performance Considerations

- **Fast Startup**: Load from cache first, sync in background
- **Smooth UI**: Optimistic updates for all operations
- **Background Sync**: All API calls non-blocking

### Error Handling

- **Startup Errors**: Show error state if cache load fails
- **Exercise CRUD Errors**: Show non-intrusive error notifications
- **Network Errors**: Queue operations for retry

## References

- `docs/IOS_ARCHITECTURE.md` - iOS architecture patterns
- `docs/BACKEND_ARCHITECTURE.md` - Backend API patterns
- `ios/healthy/healthy/Views/ExercisesView.swift` - Current exercises UI
- `ios/healthy/healthy/ViewModels/SummaryViewModel.swift` - Current summary implementation
- `backend/routers/exercises.py` - Backend exercise endpoints

