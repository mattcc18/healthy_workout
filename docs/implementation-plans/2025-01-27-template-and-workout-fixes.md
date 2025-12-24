# PRD: Template Duplication, Delete Bug, Exercise Drawer Performance, and Active Workout Set UI

**Date**: 2025-01-27  
**Type**: Bug Fixes + Performance Enhancement + UI Improvement  
**Status**: Draft

## Summary

Fix template duplication on save, incorrect template deletion, slow exercise drawer in template editor, and improve active workout set submission UI with proper checkmark color and timer behavior.

## Reference Architecture

- **Frontend**: `docs/IOS_ARCHITECTURE.md` - iOS SwiftUI MVVM architecture
- **Backend**: `docs/BACKEND_ARCHITECTURE.md` - FastAPI with Supabase
- **Project Overview**: `docs/PROJECT_OVERVIEW.md` - Tech stack and deployment

## Step 1: Core Areas to Explore

### Investigation

1. **Template Duplication on Save**: Verify why saving creates two versions
   - **FINDING**: `TemplateEditorView.saveTemplate()` (line 118-131) adds template to `workoutStore.templates` optimistically
   - **FINDING**: `TemplateEditorViewModel.saveOptimistically()` (line 105-146) also updates cache
   - **FINDING**: `MainTabView` has `onDisappear` (line 119-123, 127-131) that calls `refreshTemplates()` which fetches from server
   - **FINDING**: Optimistic template uses temporary UUID, server returns different ID
   - **LOCATION**: `ios/healthy/healthy/Views/TemplateEditorView.swift:118-131`, `ios/healthy/healthy/ViewModels/TemplateEditorViewModel.swift:105-146`
   - **ISSUE**: Both optimistic add and server refresh add the template, causing duplicates

2. **Incorrect Template Deletion**: Verify why delete removes wrong template
   - **FINDING**: `MainTabView.deleteTemplates()` (line 136-160) uses `firstIndex(where: { $0.id == template.id })`
   - **FINDING**: `TemplateRow.deleteTemplate()` (line 184-208) also uses `firstIndex(where: { $0.id == template.id })`
   - **FINDING**: If templates list has duplicates or changes, index might be wrong
   - **LOCATION**: `ios/healthy/healthy/Views/MainTabView.swift:136-160, 184-208`
   - **ISSUE**: Index-based deletion with potential duplicates causes wrong template deletion

3. **Slow Exercise Drawer**: Verify why exercise drawer is slow
   - **FINDING**: `AddExerciseToTemplateView` creates new `ExercisesViewModel` (line 11)
   - **FINDING**: Calls `loadExercises()` in `.task` (line 118-120) which loads from API
   - **FINDING**: `WorkoutStore` already has exercises loaded in `exercises` property
   - **LOCATION**: `ios/healthy/healthy/Views/AddExerciseToTemplateView.swift:11, 118-120`
   - **ISSUE**: Re-loading exercises from API instead of reusing already loaded exercises

4. **Active Workout Set UI**: Verify set submission behavior
   - **FINDING**: `InlineSetRow` shows checkmark as green when `set.completed_at != nil` (line 207-209)
   - **FINDING**: `saveSet()` calls `startRestTimer()` which restarts timer (line 237-238)
   - **FINDING**: Timer restarts even when editing/resubmitting a set
   - **LOCATION**: `ios/healthy/healthy/Views/ActiveWorkoutView.swift:173-264`
   - **ISSUE**: Checkmark should be blue, timer shouldn't restart on edit/resubmit

### Expected Behavior

#### User Stories

```gherkin
Scenario: Save template without duplication
  Given the user is editing a workout template
  When the user saves the template
  Then only one version of the template exists
  And the template appears in the list once
  And the template syncs to the server correctly

Scenario: Delete correct template
  Given the user is viewing the templates list
  When the user swipes to delete a specific template
  Then only that template is deleted
  And no other templates are affected
  And the deletion syncs to the server

Scenario: Fast exercise drawer
  Given the user is creating or editing a template
  When the user opens the exercise drawer
  Then exercises appear immediately (<100ms)
  And no loading spinner is shown
  And exercises are already loaded from main exercises page

Scenario: Set submission with blue checkmark
  Given the user is in an active workout
  When the user submits a set by clicking the circle
  Then the circle changes to a blue checkmark
  And the set is marked as completed
  And the rest timer starts if configured

Scenario: Edit set without restarting timer
  Given the user has submitted a set and timer is running
  When the user edits and resubmits the same set
  Then the timer does not restart
  And the timer continues from where it was
  And the set updates correctly
```

#### Screen Behaviors

```gherkin
Scenario: Template save flow
  Given a template is being saved
  When save is triggered
  Then optimistic template is added once
  And server sync happens in background
  And refresh doesn't add duplicate
  And list shows single template

Scenario: Template delete flow
  Given a template list with multiple templates
  When user deletes template at index N
  Then template at index N is removed
  And no other templates are affected
  And deletion is confirmed visually

Scenario: Exercise drawer performance
  Given exercises are already loaded in WorkoutStore
  When exercise drawer opens
  Then exercises display immediately
  And no API call is made
  And search/filter works instantly

Scenario: Set submission UI
  Given a set is not completed
  When user clicks the circle button
  Then circle changes to blue checkmark
  And set is marked completed
  And timer starts if rest time configured
```

#### Technical Validation

```gherkin
Scenario: Prevent template duplication
  Given a template is saved optimistically
  When server response arrives
  Then optimistic template is replaced, not added
  And refresh checks for existing template before adding
  And cache update doesn't create duplicates

Scenario: Correct template deletion
  Given a template list with potential duplicates
  When delete is triggered
  Then exact template ID is used for deletion
  And index is not relied upon for identification
  And deletion is confirmed by ID match

Scenario: Reuse loaded exercises
  Given WorkoutStore has exercises loaded
  When exercise drawer opens
  Then exercises are passed directly from WorkoutStore
  And no new API call is made
  And ExercisesViewModel is not created

Scenario: Set completion state
  Given a set is submitted
  When set.completed_at is set
  Then checkmark shows blue color
  And timer only starts if not already running
  And timer doesn't restart on edit/resubmit
```

### Core Functionality

1. **Template Save**: Prevent duplicate creation by replacing optimistic template with server response
2. **Template Delete**: Use template ID instead of index for reliable deletion
3. **Exercise Drawer**: Reuse exercises from WorkoutStore instead of reloading
4. **Set Submission**: Show blue checkmark and prevent timer restart on edit/resubmit

### Scope/Boundaries

**In Scope:**
- Fix template duplication on save
- Fix incorrect template deletion
- Speed up exercise drawer by reusing loaded exercises
- Change checkmark color to blue
- Prevent timer restart on set edit/resubmit

**Out of Scope:**
- Template versioning or history
- Bulk template operations
- Exercise drawer search/filter improvements (already works)
- Timer pause/resume functionality

### File Requirements

**iOS Files to Modify:**
- `ios/healthy/healthy/Views/TemplateEditorView.swift` - Fix duplicate template creation
- `ios/healthy/healthy/ViewModels/TemplateEditorViewModel.swift` - Update cache replacement logic
- `ios/healthy/healthy/Views/MainTabView.swift` - Fix template deletion to use ID
- `ios/healthy/healthy/Views/AddExerciseToTemplateView.swift` - Reuse exercises from WorkoutStore
- `ios/healthy/healthy/Views/ActiveWorkoutView.swift` - Fix checkmark color and timer behavior

**Backend Files:**
- No backend changes required

**New Files:**
- None

### Data Schema

**No database schema changes required.** All fixes are UI and logic improvements.

### Design/UI

**UI Changes Required:**
- Set checkmark color: Change from green to blue when completed
- Exercise drawer: Remove loading spinner, show exercises immediately
- Template list: Ensure no duplicates appear

**State Management:**
- Template save: Replace optimistic template instead of adding
- Template delete: Use ID-based deletion
- Exercise drawer: Pass exercises directly from WorkoutStore
- Set completion: Track completion state and timer status

### State/Interactions

**State Management Pattern:**
- Continue using `@Published` properties in ViewModels
- Track template save state to prevent duplicates
- Use template ID for deletion instead of index
- Pass exercises as parameter instead of loading in drawer
- Track set completion and timer state separately

## Step 2: Design Clarity Check

**⚠️ TRIGGER**: UI changes and state management fixes required

### Screen Design Checklist

1. **Screen Purpose**: ✅ Clear
   - Template editor: Create/edit templates without duplicates
   - Exercise drawer: Quickly select exercises from already-loaded list
   - Active workout: Submit sets with clear visual feedback

2. **Input → Output Mapping**: ✅ Clear
   - Template save: User saves → Single template added → Syncs in background
   - Template delete: User deletes → Correct template removed → Syncs in background
   - Exercise drawer: User opens → Exercises show immediately → User selects
   - Set submit: User clicks circle → Blue checkmark appears → Timer starts (if not running)

3. **Key Actions Hierarchy**: ✅ Clear
   - Template editor: Save (primary) → Add exercise (secondary)
   - Exercise drawer: Select exercise (primary) → Search/filter (secondary)
   - Active workout: Submit set (primary) → Edit set (secondary)

4. **Layout Skeleton**: ✅ Clear - No layout changes needed

5. **Visual Chunks**: ✅ Clear - Checkmark color change only

6. **Behavior Clarity**: ✅ Clear - Gherkin scenarios defined above

**✅ GATE**: Design clarity check passed.

## Step 3: Implementation Plan

### Goals

1. **Fix Template Duplication**: Replace optimistic template instead of adding duplicate
2. **Fix Template Deletion**: Use template ID for reliable deletion
3. **Speed Up Exercise Drawer**: Reuse exercises from WorkoutStore
4. **Improve Set UI**: Blue checkmark and prevent timer restart on edit

### User Stories

See Step 1 "Expected Behavior" section above for complete Gherkin scenarios.

### Functional Requirements

1. **FR-1: Prevent Template Duplication**
   - When saving template, replace optimistic template with server response
   - Check for existing template before adding in refresh
   - Update cache without creating duplicates

2. **FR-2: Fix Template Deletion**
   - Use template ID for deletion instead of index
   - Verify template ID matches before deletion
   - Handle deletion errors gracefully

3. **FR-3: Fast Exercise Drawer**
   - Pass exercises from WorkoutStore to AddExerciseToTemplateView
   - Remove ExercisesViewModel creation in drawer
   - Display exercises immediately without loading

4. **FR-4: Blue Checkmark for Sets**
   - Change checkmark color from green to blue when set is completed
   - Show blue checkmark immediately on submission

5. **FR-5: Prevent Timer Restart on Edit**
   - Check if timer is already running before starting
   - Don't restart timer when editing/resubmitting a set
   - Only start timer on first submission

### Non-Goals

- Template versioning or history
- Bulk template operations
- Exercise drawer UI redesign
- Timer pause/resume functionality
- Set undo functionality

### Success Metrics

1. **Template Save**: No duplicates created, single template in list
2. **Template Delete**: Correct template deleted, no other templates affected
3. **Exercise Drawer**: Opens in <100ms, no loading spinner
4. **Set Submission**: Blue checkmark appears, timer doesn't restart on edit

### Affected Files

**iOS:**
- `ios/healthy/healthy/Views/TemplateEditorView.swift` (MODIFY - fix duplicate creation)
- `ios/healthy/healthy/ViewModels/TemplateEditorViewModel.swift` (MODIFY - replace instead of add)
- `ios/healthy/healthy/Views/MainTabView.swift` (MODIFY - use ID for deletion)
- `ios/healthy/healthy/Views/AddExerciseToTemplateView.swift` (MODIFY - reuse exercises)
- `ios/healthy/healthy/Views/ActiveWorkoutView.swift` (MODIFY - blue checkmark, timer logic)

**Backend:**
- No backend changes required

**New Files:**
- None

### 🔍 Implementation Assumptions

#### Backend Assumptions (MUST AUDIT)

- **API Endpoint**: `POST /templates` returns template with server-assigned ID (CERTAIN - line 236 in `NetworkManager.swift`)
- **API Endpoint**: `PUT /templates/{id}` returns updated template (CERTAIN - line 240)
- **API Endpoint**: `DELETE /templates/{id}` deletes by ID (CERTAIN - line 244)
- **Response Format**: Template endpoints return `{"status": "success", "template": {...}}` (CERTAIN - verified)

#### Frontend Assumptions (MUST AUDIT)

- **Property**: `WorkoutStore.exercises` contains loaded exercises (CERTAIN - line 13 in `WorkoutStore.swift`)
- **Property**: `WorkoutStore.templates` is @Published array (CERTAIN - line 19)
- **Method**: `TemplateEditorViewModel.saveOptimistically()` returns optimistic template (CERTAIN - line 105)
- **Method**: `ActiveWorkoutViewModel.updateSet()` updates set state (CERTAIN - line 58)
- **Method**: `ActiveWorkoutViewModel.startRestTimer()` starts timer (CERTAIN - line 105)
- **Property**: `WorkoutSet.completed_at` tracks completion (CERTAIN - verified in models)
- **View**: `AddExerciseToTemplateView` creates new ExercisesViewModel (CERTAIN - line 11)

#### Database Schema Assumptions (MUST AUDIT)

- **Table**: `workout_templates` exists (CERTAIN - verified in DB_DESIGN.md)
- **Column**: `workout_templates.id` is unique (CERTAIN - verified)
- **Relationship**: Templates have unique IDs (CERTAIN - verified)

### Git Strategy

**Branch**: `feature/template-and-workout-fixes`

**Commit Checkpoints:**

1. **Phase 1: Fix Template Duplication**
   - `git commit -m "fix(ios): prevent template duplication on save"`
   - Replace optimistic template instead of adding duplicate
   - Update cache replacement logic

2. **Phase 2: Fix Template Deletion**
   - `git commit -m "fix(ios): use template ID for reliable deletion"`
   - Change deletion to use ID instead of index
   - Verify ID match before deletion

3. **Phase 3: Speed Up Exercise Drawer**
   - `git commit -m "perf(ios): reuse exercises from WorkoutStore in drawer"`
   - Pass exercises as parameter
   - Remove ExercisesViewModel creation

4. **Phase 4: Fix Set Submission UI**
   - `git commit -m "fix(ios): blue checkmark and prevent timer restart on edit"`
   - Change checkmark color to blue
   - Prevent timer restart on edit/resubmit

### QA Strategy

#### LLM Self-Test

1. **Template Duplication Verification**
   - Verify only one template exists after save
   - Verify optimistic template is replaced
   - Verify refresh doesn't add duplicate

2. **Template Deletion Verification**
   - Verify correct template is deleted
   - Verify deletion by ID works correctly
   - Verify no other templates are affected

3. **Exercise Drawer Performance Verification**
   - Verify exercises appear immediately
   - Verify no API call is made
   - Verify exercises come from WorkoutStore

4. **Set Submission Verification**
   - Verify blue checkmark appears
   - Verify timer doesn't restart on edit
   - Verify set completion state is correct

#### Manual User Verification

1. **Template Save Test**
   - Create new template
   - Verify only one appears in list
   - Edit existing template
   - Verify no duplicate created

2. **Template Delete Test**
   - Delete template from list
   - Verify correct template is deleted
   - Verify no other templates affected

3. **Exercise Drawer Test**
   - Open exercise drawer in template editor
   - Verify exercises appear immediately
   - Verify search/filter works

4. **Set Submission Test**
   - Submit a set in active workout
   - Verify blue checkmark appears
   - Edit and resubmit set
   - Verify timer doesn't restart

## Implementation Notes

### Key Changes Required

1. **Template Save Fix**
   - In `TemplateEditorView.saveTemplate()`, check if template exists before adding
   - In `TemplateEditorViewModel.saveOptimistically()`, replace template in cache instead of adding
   - In `MainTabView.onDisappear`, check for existing template before refresh

2. **Template Delete Fix**
   - Change `deleteTemplates()` to use template ID
   - Change `TemplateRow.deleteTemplate()` to use template ID
   - Verify ID match before deletion

3. **Exercise Drawer Performance**
   - Modify `AddExerciseToTemplateView` to accept exercises as parameter
   - Remove `ExercisesViewModel` creation
   - Pass exercises from `WorkoutStore` when opening drawer

4. **Set Submission UI**
   - Change checkmark color from green to blue in `InlineSetRow`
   - Check if timer is running before starting in `saveSet()`
   - Only start timer on first submission, not on edit/resubmit

### Migration Path

**No data migration needed.** Changes are logic and UI improvements.

### Performance Considerations

- **Exercise Drawer**: Instant display by reusing loaded exercises
- **Template Operations**: Prevent unnecessary API calls and duplicates
- **Set Submission**: Immediate UI feedback without delays

### Error Handling

- **Template Save Errors**: Show error if save fails, don't create duplicate
- **Template Delete Errors**: Restore template if deletion fails
- **Exercise Drawer Errors**: Fallback to loading if exercises not available
- **Set Submission Errors**: Handle set update failures gracefully

## References

- `docs/IOS_ARCHITECTURE.md` - iOS architecture patterns
- `docs/BACKEND_ARCHITECTURE.md` - Backend API patterns
- `ios/healthy/healthy/Views/TemplateEditorView.swift` - Current template editor
- `ios/healthy/healthy/Views/AddExerciseToTemplateView.swift` - Current exercise drawer
- `ios/healthy/healthy/Views/ActiveWorkoutView.swift` - Current active workout UI

