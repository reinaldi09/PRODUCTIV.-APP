# Productivity AI Backend

AI-powered task prioritization and productivity management system built with FastAPI, PostgreSQL, and Groq AI.

## Features

- 🤖 AI-powered task prioritization using advanced algorithms
- 👤 User profile management with personalized recommendations
- 📊 Task scoring and rebalancing system
- 🎯 Goal tracking and progress monitoring
- 💬 AI-generated motivational content and mental health tips
- 🔐 Supabase authentication integration

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **AI**: Groq API, OpenRouter (Llama models), Google Gemini
- **Authentication**: Frontend-handled (Supabase)
- **Containerization**: Docker & Docker Compose

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── database/
│   │   ├── db.py           # Database configuration
│   │   └── model.py        # SQLAlchemy models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── tasks.py        # Task management endpoints
│   │   ├── profile.py      # User profile endpoints
│   │   ├── goals.py        # Goal management endpoints
│   │   └── feedback.py     # Feedback endpoints
│   ├── scripts/
│   │   ├── __init__.py
│   │   └── init_db.py      # Database initialization script
│   ├── generate/           # AI generation scripts
│   ├── input/             # Data input utilities
│   └── storage/           # Static files and prompts
├── tests/                 # Test files (routes)
├── Dockerfile            # Docker container configuration
├── docker-compose.yml    # Multi-container orchestration
├── .env                  # Environment variables (create from .env.example)
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd productivity-backend-fastapi
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your actual configuration values
   ```

3. **Start the application**
   ```bash
   docker-compose up --build
   ```

   The application will automatically:
   - Initialize the PostgreSQL database
   - Run database migrations
   - Start the FastAPI server on port 8000

4. **Access the API**
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Alternative Docs: http://localhost:8000/redoc

### Database Initialization

If you need to manually initialize/reset the database:

```bash
# Run database initialization script
docker-compose exec app python app/scripts/init_db.py
```

Or locally:
```bash
python app/scripts/init_db.py
```

### Local Development

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## Environment Variables

Create a `.env` file with the following variables:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/productivity_db

# AI Configuration
GROQ_API_KEY=your_groq_api_key_here
OPENROUTER_API_KEY=your_openrouter_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Application
DEBUG=True
SECRET_KEY=your_secret_key
```

## API Endpoints

### Tasks
- `POST /api/add-task` - Create new task
- `GET /api/tasks` - Get user tasks
- `POST /api/task-done` - Update task status
- `POST /api/update-due-date` - Update task due date

### Profile
- `POST /api/create-profile` - Create user profile
- `POST /api/update-profile` - Update user profile
- `GET /api/profile` - Get user profile with AI recommendations
- `GET /api/profile-recommendations` - Get AI recommendations only

### Goals
- `POST /api/goals` - Update user goals
- `GET /api/goals` - Get user goals

### Feedback
- `POST /api/feedback` - Submit user feedback

## Database Schema

The application uses PostgreSQL with the following main tables:

- **profile_user**: User profiles and basic information
- **task_user**: User tasks with AI-generated scores
- **task_profile_update**: AI-generated profile recommendations
- **task_feedback_ai**: User feedback for AI improvement

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black app/
isort app/
```

### Database Migrations
The application uses SQLAlchemy's `create_all()` for schema management. For production, consider using Alembic for proper migrations.

## Deployment

### Production Docker Setup
```bash
# Build and run in production mode
docker-compose -f docker-compose.yml up -d
```

### Environment Considerations
- Set `DEBUG=False` in production
- Use proper CORS origins instead of `["*"]`
- Configure proper database credentials
- Set up proper logging and monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.