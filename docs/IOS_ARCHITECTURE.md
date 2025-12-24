# iOS Architecture

## Overview

The iOS application is built with SwiftUI following the MVVM (Model-View-ViewModel) architecture pattern. It features offline-first design with local caching, automatic data synchronization, and a clean separation of concerns.

## Architecture Pattern

- **Framework**: SwiftUI
- **Architecture**: MVVM (Model-View-ViewModel)
- **State Management**: ObservableObject, @StateObject, @EnvironmentObject
- **Networking**: URLSession with async/await
- **Caching**: Local file-based caching with automatic sync

## Project Structure

```
ios/healthy/healthy/
├── Views/                    # SwiftUI views
│   ├── ContentView.swift    # Root view with auth routing
│   ├── MainTabView.swift    # Tab navigation
│   ├── LoginView.swift      # Authentication UI
│   ├── SummaryView.swift    # Dashboard/analytics
│   ├── ExercisesView.swift   # Exercise browser
│   ├── ActiveWorkoutView.swift # Active workout tracking
│   └── TemplateEditorView.swift # Template creation/editing
│
├── ViewModels/              # View models (business logic)
│   ├── ActiveWorkoutViewModel.swift
│   ├── BodyWeightViewModel.swift
│   ├── ExercisesViewModel.swift
│   ├── SummaryViewModel.swift
│   └── TemplateEditorViewModel.swift
│
├── Models/                  # Data models
│   ├── AuthModels.swift     # Authentication models
│   ├── BodyWeightModels.swift
│   ├── ExerciseModels.swift
│   └── WorkoutModels.swift
│
├── Network/                 # Network layer
│   └── NetworkManager.swift # API client
│
├── DataStore/              # Local caching and storage
│   ├── DataSyncManager.swift      # Centralized sync coordinator
│   ├── TemplateCache.swift        # Template caching
│   ├── ExerciseCache.swift        # Exercise caching
│   ├── WorkoutHistoryCache.swift  # Workout history caching
│   ├── BodyWeightCache.swift      # Body weight caching
│   ├── SummaryDataCache.swift     # Analytics caching
│   ├── LocalWorkoutStore.swift    # Active workout persistence
│   └── WorkoutStore.swift         # Workout state management
│
├── Managers/               # Business logic managers
│   └── AuthManager.swift   # Authentication state management
│
└── Utils/                  # Utilities
    └── StringExtensions.swift
```

## Core Components

### 1. Views Layer

#### ContentView
**Purpose**: Root view that handles authentication routing
- Shows `LoginView` when not authenticated
- Shows `MainTabView` when authenticated
- Handles token expiration notifications
- Manages app lifecycle sync triggers

#### MainTabView
**Purpose**: Main navigation container
- Tab-based navigation
- Dynamic "Active" tab when workout is in progress
- Auto-switches to active workout tab
- Contains: Summary, Workouts, Exercises, Active (conditional), Profile

#### Key Views
- **LoginView**: Email/password authentication
- **SummaryView**: Dashboard with analytics
- **ExercisesView**: Browse and create exercises
- **ActiveWorkoutView**: Real-time workout tracking
- **TemplateEditorView**: Create/edit workout templates

### 2. ViewModels Layer

ViewModels handle business logic and state management for their respective views:

- **ActiveWorkoutViewModel**: Manages active workout state, set updates
- **BodyWeightViewModel**: Body weight entry and history
- **ExercisesViewModel**: Exercise browsing and creation
- **SummaryViewModel**: Analytics data presentation
- **TemplateEditorViewModel**: Template creation and editing logic

### 3. Models Layer

**AuthModels.swift:**
- `AuthRequest`: Login/signup request
- `AuthResponse`: Authentication response with tokens

**WorkoutModels.swift:**
- `WorkoutSession`: Complete workout session
- `WorkoutSet`: Individual set within workout
- `WorkoutTemplate`: Template definition
- `TemplateExercise`: Exercise within template

**ExerciseModels.swift:**
- `Exercise`: Exercise definition
- `ExerciseCreate`: Exercise creation request

**BodyWeightModels.swift:**
- `BodyWeight`: Body weight entry
- `BodyWeightCreate`: Creation request

### 4. Network Layer

#### NetworkManager
**Purpose**: Centralized API client

**Key Features:**
- Singleton pattern
- Token management (in-memory + UserDefaults)
- Automatic token injection in requests
- Error handling with custom `NetworkError` enum
- Base URL configuration (simulator vs device)

**Endpoints:**
- Authentication: `signup()`, `login()`
- Exercises: `getExercises()`, `createExercise()`
- Templates: Full CRUD operations
- Workouts: Active workout, history, completion
- Body Weights: Get and create
- Analytics: `getWorkoutVolume()`

**Error Handling:**
- `NetworkError` enum with descriptive messages
- Automatic 401 handling (token expiration)
- Network connectivity detection
- Detailed error logging

### 5. Data Store Layer

#### DataSyncManager
**Purpose**: Centralized data synchronization coordinator

**Features:**
- 4-hour cache expiration policy
- Automatic sync on app foreground
- Per-data-type sync methods
- Force sync capabilities
- Parallel sync execution

**Sync Methods:**
- `syncIfNeeded()`: Checks cache age and syncs if stale
- `syncAllData()`: Force sync all data types
- Individual sync methods per data type

#### Cache Implementations

**TemplateCache:**
- Stores workout templates
- Cache date tracking
- Async save/load operations

**ExerciseCache:**
- Stores exercise library
- Includes verified and custom exercises

**WorkoutHistoryCache:**
- Stores completed workout history
- Used for summary and analytics

**BodyWeightCache:**
- Stores body weight entries
- Chronological ordering

**SummaryDataCache:**
- Stores analytics data
- Workout volume calculations

**LocalWorkoutStore:**
- Active workout persistence
- Offline workout support
- Force sync on background

**WorkoutStore:**
- Central workout state management
- Active workout tracking
- Template management
- ObservableObject for UI updates

### 6. Managers Layer

#### AuthManager
**Purpose**: Authentication state management

**Features:**
- Singleton pattern
- ObservableObject for UI updates
- Token storage and retrieval
- User email tracking
- Logout functionality
- Automatic token expiration handling

## State Management

### Observable Pattern
- ViewModels conform to `ObservableObject`
- Views use `@StateObject` for owned view models
- Views use `@EnvironmentObject` for shared managers (AuthManager)
- `@Published` properties trigger UI updates

### State Flow
1. **User Action** → View
2. **View** → ViewModel method
3. **ViewModel** → NetworkManager or DataStore
4. **NetworkManager** → API call
5. **Response** → Update ViewModel state
6. **State Change** → UI automatically updates

## Routing & Navigation

### Navigation Structure
```
ContentView
├── LoginView (unauthenticated)
└── MainTabView (authenticated)
    ├── SummaryView (Tab 0)
    ├── TemplatesView (Tab 1)
    ├── ExercisesView (Tab 2)
    ├── ActiveWorkoutView (Tab 3, conditional)
    └── ProfileView (Tab 4)
```

### Navigation Patterns
- **Tab Navigation**: MainTabView with TabView
- **Navigation Links**: For detail views
- **Sheets**: For modal presentations (template editor)
- **Programmatic**: Tab switching based on workout state

## Offline Support

### Caching Strategy
1. **Cache on Load**: Data cached when fetched
2. **Cache Expiration**: 4-hour TTL
3. **Automatic Sync**: On app foreground
4. **Force Sync**: On data mutations
5. **Offline First**: UI shows cached data immediately

### Active Workout Persistence
- Active workouts saved to local storage
- Survives app termination
- Auto-syncs when app resumes
- Force sync on background

## Data Synchronization

### Sync Triggers
1. **App Foreground**: Automatic sync if cache stale
2. **Manual Refresh**: Pull-to-refresh in views
3. **Data Mutations**: Force sync after create/update/delete
4. **Background**: Force sync active workout

### Sync Flow
```
User Action / App Event
    ↓
DataSyncManager.syncIfNeeded()
    ↓
Check Cache Age
    ↓
If Stale → NetworkManager API Call
    ↓
Update Cache
    ↓
Update UI (via ViewModels)
```

## Error Handling

### Network Errors
- **No Connection**: User-friendly message
- **401 Unauthorized**: Automatic logout
- **Server Errors**: Status code display
- **Decoding Errors**: Detailed logging

### User Experience
- Error messages in alerts
- Retry mechanisms where appropriate
- Graceful degradation (show cached data)
- Loading states during operations

## Key Features

### 1. Active Workout Tracking
- Real-time set updates
- Rest timer functionality
- Exercise addition during workout
- Workout completion with volume calculation

### 2. Template Management
- Create/edit workout templates
- Exercise reordering
- Default sets/reps/weight configuration
- Template-based workout start

### 3. Exercise Library
- Browse verified exercises
- Create custom exercises
- Exercise search and filtering

### 4. Analytics Dashboard
- Workout volume tracking
- Progress visualization
- Historical data

### 5. Body Weight Tracking
- Weight entry with timestamps
- Historical weight view
- Integration with analytics

## Development Guidelines

### Adding New Features
1. Create model in `Models/`
2. Add API methods to `NetworkManager`
3. Create cache in `DataStore/` if needed
4. Create ViewModel in `ViewModels/`
5. Create View in `Views/`
6. Add sync logic to `DataSyncManager`

### State Management
- Use `@StateObject` for view-owned state
- Use `@EnvironmentObject` for shared state
- Keep ViewModels focused and testable
- Minimize business logic in Views

### Network Calls
- Always use async/await
- Handle errors gracefully
- Show loading states
- Update cache after successful calls

### Caching
- Cache all list data
- Use 4-hour TTL standard
- Force sync after mutations
- Show cached data immediately

## Testing Considerations

### Unit Testing
- ViewModels: Test business logic
- NetworkManager: Mock URLSession
- Cache implementations: Test save/load

### UI Testing
- Navigation flows
- User interactions
- Error states
- Loading states

## Performance Optimizations

1. **Lazy Loading**: Load data on demand
2. **Caching**: Reduce API calls
3. **Background Sync**: Non-blocking updates
4. **Image Caching**: Future enhancement
5. **Pagination**: For large lists (future)

## Future Enhancements

- Real-time workout sync
- Push notifications
- Widget support
- Apple Watch companion app
- Dark mode optimization
- Accessibility improvements
- Unit tests and UI tests
- Performance profiling
- Analytics integration

