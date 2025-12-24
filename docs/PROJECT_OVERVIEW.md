# Project Overview

## Healthy Workout Application

A comprehensive workout tracking application with a FastAPI backend and iOS SwiftUI frontend, designed to help users track workouts, exercises, body weight, and analyze fitness progress.

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.x)
- **Database**: Supabase (PostgreSQL with Row Level Security)
- **Authentication**: Supabase Auth (JWT-based)
- **API Style**: RESTful API
- **Dependencies**:
  - `fastapi` - Web framework
  - `supabase` - Supabase Python client
  - `python-dotenv` - Environment variable management
  - `pydantic` - Data validation
  - `python-jose` - JWT token handling
  - `python-dateutil` - Date parsing utilities

### Frontend (iOS)
- **Framework**: SwiftUI
- **Language**: Swift
- **Architecture**: MVVM (Model-View-ViewModel)
- **State Management**: 
  - `@StateObject` / `@ObservedObject` for local state
  - `@EnvironmentObject` for shared state
  - Custom stores (WorkoutStore, AuthManager)
- **Networking**: URLSession with async/await
- **Caching**: Local file-based caching with UserDefaults
- **Minimum iOS Version**: iOS 15.0+

### Database
- **Provider**: Supabase (PostgreSQL)
- **Features**:
  - Row Level Security (RLS) for data isolation
  - Real-time subscriptions (future)
  - Automatic API generation
- **Schema**: See `supabase/DB_DESIGN.md` for full schema

## Project Structure

```
healthy_workout/
├── backend/              # FastAPI backend application
│   ├── main.py          # Application entry point
│   ├── auth.py          # Authentication utilities
│   ├── database.py      # Supabase client setup
│   ├── models/          # Pydantic models
│   └── routers/         # API route handlers
├── ios/                  # iOS SwiftUI application
│   └── healthy/
│       └── healthy/
│           ├── Views/           # SwiftUI views
│           ├── ViewModels/      # View models
│           ├── Models/          # Data models
│           ├── Network/         # Network layer
│           ├── DataStore/       # Local caching
│           ├── Managers/       # Business logic managers
│           └── Utils/          # Utilities
├── supabase/            # Database schema documentation
├── scripts/             # Utility scripts
└── docs/                # Project documentation
```

## Environment Setup

### Backend Environment Variables

Create a `.env` file in the project root:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
```

### Backend Setup

1. Install Python dependencies:
```bash
pip install fastapi uvicorn supabase python-dotenv pydantic python-jose python-dateutil
```

2. Run the development server:
```bash
# From project root
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- Local: `http://localhost:8000`
- Network: `http://<your-ip>:8000`
- API Docs: `http://localhost:8000/docs`

### iOS Setup

1. Open `ios/healthy/healthy.xcodeproj` in Xcode
2. Configure network base URL in `NetworkManager.swift`:
   - Simulator: `http://localhost:8000`
   - Physical device: `http://<your-mac-ip>:8000`
3. Build and run on simulator or device

### Database Setup

1. Set up Supabase project at https://supabase.com
2. Run migrations from `supabase/DB_DESIGN.md`
3. Configure Row Level Security policies
4. Set environment variables in backend `.env`

## Deployment

### Backend Deployment

**Recommended Platforms:**
- **Railway**: Easy deployment with environment variables
- **Render**: Free tier available
- **Heroku**: Traditional PaaS option
- **DigitalOcean App Platform**: Simple deployment
- **AWS/GCP/Azure**: For production scale

**Deployment Steps:**
1. Set environment variables (`SUPABASE_URL`, `SUPABASE_ANON_KEY`)
2. Install dependencies: `pip install -r requirements.txt`
3. Run with: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
4. Update iOS app base URL to production endpoint

### iOS Deployment

1. Configure App Store Connect
2. Update `NetworkManager.swift` with production API URL
3. Archive and upload via Xcode
4. Submit for App Store review

## Development Workflow

### Backend Development
- Use FastAPI's automatic reload: `uvicorn backend.main:app --reload`
- API documentation available at `/docs` (Swagger UI)
- Test endpoints using the interactive docs or Postman

### iOS Development
- Use Xcode's preview system for rapid UI iteration
- Test on both simulator and physical devices
- Network debugging: Check console logs for API calls
- Cache management: Clear app data to reset caches

## Key Features

1. **Workout Tracking**
   - Create workout templates
   - Start workouts from templates
   - Track sets, reps, weight, rest time
   - Complete and save workouts

2. **Exercise Management**
   - Browse verified exercises
   - Create custom exercises
   - Link exercises to body parts

3. **Body Weight Tracking**
   - Record body weight over time
   - View weight history

4. **Analytics**
   - Workout volume calculations
   - Progress tracking
   - Historical data analysis

5. **Offline Support**
   - Local caching of templates, exercises, history
   - Automatic sync when online
   - Active workout persistence

## API Base URL Configuration

### Development
- **Backend**: `http://localhost:8000` (simulator) or `http://<mac-ip>:8000` (device)
- **Production**: Update in `NetworkManager.swift` and backend deployment

## Security

- **Authentication**: JWT tokens via Supabase Auth
- **Authorization**: Row Level Security (RLS) in Supabase
- **API Security**: Bearer token authentication on all protected routes
- **Data Isolation**: User data isolated via RLS policies

## Future Enhancements

- Real-time workout sync
- Social features (sharing workouts)
- Advanced analytics and charts
- Exercise video demonstrations
- Workout recommendations
- Export data functionality

