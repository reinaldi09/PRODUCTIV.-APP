# AI Productivity Dashboard - Full-Stack Version

A complete full-stack productivity dashboard with user authentication, modular frontend architecture, and comprehensive task management. Features Supabase authentication, Node.js/Express frontend, FastAPI backend, and PostgreSQL database.

## File Structure

```
PRODUCTIV---Your-AI-Partner-for-Smarter-Productivity/
├── server.js                    # Node.js/Express server with authentication & API proxy
├── main.py                      # FastAPI backend (external - not in this repo)
├── docker-compose.yml           # Docker orchestration for frontend
├── Dockerfile                   # Frontend container configuration
├── .env                        # Environment variables (Supabase credentials)
├── package.json                # Node.js dependencies
├── package-lock.json           # Lock file for dependencies
├── public/                     # Static HTML files
│   ├── index.html              # Main dashboard HTML file
│   ├── login.html              # Login page
│   ├── signup.html             # Signup page
│   ├── signup_success.html     # Signup success page
│   ├── error.html              # Error page
│   └── private.html            # Protected page (legacy)
├── src/                        # Modular JavaScript frontend
│   ├── config.js               # Configuration and API endpoints
│   ├── utils.js                # Utility functions (date parsing, DOM helpers, etc.)
│   ├── data-fetchers.js        # Data fetching functions with fallback handling
│   ├── renderers.js            # All rendering functions for different sections
│   ├── main.js                 # Main application logic and state management
│   ├── handlers.js             # Event handlers and form submissions
│   └── assets/                 # Static assets
│       └── productiv-logo.jpeg # Logo image
├── tests/                      # Test files
│   ├── server_test.js          # API testing script
│   └── test_login.js           # Login testing script
└── README.md                   # This documentation
```

## Architecture Overview

### 🏗️ **Full-Stack Architecture**
- **Frontend**: Node.js/Express server serving static files + API proxy
- **Backend**: FastAPI (Python) with PostgreSQL database
- **Authentication**: Supabase Auth with JWT tokens
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Deployment**: Docker containerization

### 🔄 **Data Flow**
1. **User Authentication** → Supabase Auth
2. **Frontend Requests** → Express server (serves HTML/JS)
3. **API Calls** → Express proxy → FastAPI backend → PostgreSQL
4. **Data Response** → FastAPI → Express → Frontend

## Features

### 🔐 **Authentication System**
- Supabase authentication integration
- Secure login/signup/logout functionality
- Session management with httpOnly cookies
- Protected routes and authentication middleware
- Automatic redirect to login for unauthorized access
- JWT token forwarding to FastAPI backend

### 🏗️ **Full-Stack Architecture**
- **Frontend**: Node.js/Express server with API proxy
- **Backend**: FastAPI (Python) with PostgreSQL database
- **Database**: PostgreSQL with SQLAlchemy ORM
- Modular frontend with separated concerns
- RESTful API endpoints with proxy routing
- CORS configuration for cross-origin requests
- Docker containerization for easy deployment

### 📋 **Advanced Task Management**
- Unique task ID generation (format: T{timestamp}{random})
- AI-generated task suggestions with automatic IDs
- Manual task creation with ID assignment
- Task completion tracking with timestamps
- Status updates and progress monitoring
- Due date extension functionality
- Boolean status tracking (true/false for completed/pending)

### ✅ **Modular Frontend Architecture**
- Separated concerns into logical modules (`src/` directory)
- Clean HTML without inline JavaScript
- Event-driven architecture
- State management and data flow
- Auto-refresh with configurable intervals
- Manual refresh capability

### 👤 **User Profile Management**
- Manual job/profession input
- Manual personal status input
- Daily free time tracking (waktu_luang_harian)
- Local storage persistence
- Edit modal with form validation
- Profile data synchronization with FastAPI backend

### 🎯 **Goals Management**
- Manual goal creation and editing
- Progress tracking with percentage completion
- Target date management
- Status tracking (in_progress, completed, etc.)
- Full CRUD operations through FastAPI backend

### 📊 **Dashboard Sections**
- Main Goals with progress tracking and editing
- Priority Tasks (top 3 with scoring)
- Overdue Tasks with extension options
- Reminder Tasks with due date alerts
- Progress Charts and visualizations
- Recent Completed Tasks history

### ⚡ **Interactive Features**
- Auto-refresh with configurable intervals (1-60 minutes)
- Manual refresh capability
- Task completion with smooth animations
- Goal editing and progress updates
- Profile editing with validation
- Feedback submission system
- Data persistence across sessions

## Installation & Setup

### Prerequisites
- Docker and Docker Compose
- Node.js (v14 or higher) - for local development
- npm or yarn - for local development
- Supabase account and project
- FastAPI backend (separate repository)

### Option 1: Docker Deployment (Recommended)

#### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd PRODUCTIV---Your-AI-Partner-for-Smarter-Productivity
```

#### 2. Configure Environment Variables
Create a `.env` file in the root directory

#### 3. Start with Docker Compose
```bash
docker-compose up --build
```

#### 4. Access the Application
- Frontend: `http://localhost:3000`
- FastAPI Backend: `http://localhost:8000` (separate container)
- PostgreSQL: `localhost:5432` (internal only)

### Option 2: Local Development

#### 1. Install Dependencies
```bash
npm install
```

#### 2. Configure Environment Variables
Create a `.env` file:
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key
```

#### 3. Start the Frontend Server
```bash
npm start
# or
node server.js
```

#### 4. Start FastAPI Backend (separate terminal)
```bash
# In your FastAPI backend directory
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 5. Access the Application
- Frontend: `http://localhost:3000`
- FastAPI Backend: `http://localhost:8000`

## How to Use

### For Users
1. **Sign Up/Login**: Create an account or sign in with existing credentials
2. **Access Dashboard**: After authentication, you'll be redirected to the main dashboard
3. **Manage Tasks**: Add manual tasks or generate AI-powered task suggestions
4. **Track Progress**: Monitor goals, tasks, and productivity metrics
5. **Update Profile**: Edit your job/profession, personal status, and daily free time
6. **Manage Goals**: Create, edit, and track progress on your goals
7. **Submit Feedback**: Provide feedback to improve the system

### For Developers
1. **Modify Frontend**: Edit the modular JavaScript files in `src/` directory
2. **Update API**: Modify Express proxy endpoints in `server.js`
3. **Customize UI**: Update HTML files in `public/` and inline Tailwind CSS styles
4. **Test Changes**: Restart Docker containers and refresh your browser
5. **Database Changes**: Modify FastAPI backend (separate repository)

## API Architecture

### Frontend-Backend Communication

The application uses a **proxy architecture** where the Express server forwards API requests to the FastAPI backend:

#### Express Proxy Endpoints (`server.js`):
- `POST /api/update-profile` → `http://host.docker.internal:8000/api/update-profile`
- `POST /api/goals` → `http://host.docker.internal:8000/api/goals`
- `POST /api/task-done` → `http://host.docker.internal:8000/api/task-done`

#### FastAPI Backend Endpoints (separate repository):
- `GET /api/tasks` - Retrieve user tasks
- `GET /api/profile` - Retrieve user profile
- `GET /api/goals` - Retrieve user goals
- `POST /api/add-task` - Create new task
- `POST /api/task-done` - Update task completion status
- `POST /api/update-profile` - Update user profile
- `POST /api/goals` - Create/update goals
- `POST /api/create-profile` - Initialize user profile

### Authentication Flow

1. **User Login** → Supabase Auth → JWT Token
2. **Express Server** → Validates token → Stores in cookies
3. **API Requests** → Express proxy → Forwards JWT to FastAPI
4. **FastAPI** → Validates JWT → Processes request with user context

### Data Formats

#### Task Data Structure
```json
{
  "id": "031b7349-df0c-4877-a3f3-56222766d58a",
  "task_name": "Complete project proposal",
  "due_date": "2025-10-19",
  "category": "Priority",
  "reasoning": "High priority client project",
  "priority_score": 95,
  "status": true,
  "created_at": "2025-10-19T01:00:00Z",
  "updated_at": "2025-10-19T01:00:00Z"
}
```

#### Profile Data Structure
```json
{
  "pekerjaan": "Software Developer",
  "status": "Full-time",
  "waktu_luang_harian": 2,
  "timestamp": "2025-10-19T01:00:00.000Z",
  "action": "update_user_profile",
  "task_id": 1
}
```

#### Goals Data Structure
```json
{
  "goalId": "goal_001",
  "title": "Learn Python",
  "description": "Complete Python course",
  "progress": 50,
  "status": "in_progress",
  "target_date": "2025-12-31",
  "timestamp": "2025-10-19T01:00:00.000Z",
  "action": "update_goal",
  "task_id": 1
}
```

## Database Schema

### Core Tables (PostgreSQL with SQLAlchemy)

#### ProfileUser Table
```sql
- id: UUID (Primary Key)
- supabase_user_id: UUID (Foreign Key to Supabase Auth)
- email: String (Unique)
- name: String (Nullable)
- pekerjaan: String (Job/Profession)
- status: String (Personal Status)
- waktu_luang_harian: Integer (Daily free time in hours)
- goals_utama: String (Main goals)
- description: String (Additional description)
- progress: Integer (Progress percentage)
- target_date: Date (Goal target date)
- goal_status: String (Goal status)
- created_at: DateTime
- updated_at: DateTime
```

#### TaskUser Table
```sql
- id: UUID (Primary Key)
- profile_id: UUID (Foreign Key to ProfileUser.supabase_user_id)
- task_name: String
- reason: String
- target: Date (Due date)
- score: Numeric (Priority score)
- ai_reasoning: String (AI-generated reasoning)
- status: Boolean (True=completed, False=pending)
- created_at: DateTime
- updated_at: DateTime
```

#### GoalUser Table (if implemented)
```sql
- id: UUID (Primary Key)
- profile_id: UUID (Foreign Key to ProfileUser.supabase_user_id)
- goal_id: String (Unique goal identifier)
- title: String
- description: String
- progress: Integer (0-100)
- status: String (in_progress, completed, etc.)
- target_date: Date
- created_at: DateTime
- updated_at: DateTime
```

## Authentication & Security

### Supabase Authentication
- **JWT-based authentication** with Supabase Auth
- **Secure session management** with httpOnly cookies
- **Route protection** with automatic redirects
- **Token forwarding** from Express proxy to FastAPI backend

### Security Features
- **CORS configuration** for cross-origin requests
- **Input validation** on both frontend and backend
- **SQL injection prevention** with SQLAlchemy ORM
- **XSS protection** with secure cookie settings
- **Environment variable** protection for sensitive data

### User Profile Management
- **Persistent storage** in PostgreSQL database
- **Real-time synchronization** between frontend and backend
- **Profile editing** with validation and error handling
- **Daily free time tracking** (waktu_luang_harian field)
- **Job and status** information management

## Development & Customization

### Project Structure
```
├── public/          # Static HTML files
├── src/            # Modular JavaScript (ES6 modules)
├── tests/          # Test scripts
├── server.js       # Express server & API proxy
├── docker-compose.yml  # Container orchestration
├── Dockerfile      # Frontend containerization
└── package.json    # Node.js dependencies
```

### Adding New Features

#### Frontend Changes
1. **Add new module** in `src/` directory (e.g., `new-feature.js`)
2. **Import in HTML** files: `<script type="module" src="src/new-feature.js"></script>`
3. **Update handlers** in `handlers.js` for new interactions
4. **Update renderers** in `renderers.js` for new UI sections

#### Backend API Changes
1. **Add proxy endpoint** in `server.js` (e.g., `POST /api/new-feature`)
2. **Forward to FastAPI** backend with authentication
3. **Update config.js** with new endpoint URLs
4. **Implement FastAPI endpoint** in separate backend repository

#### Database Changes
1. **Modify SQLAlchemy models** in FastAPI backend
2. **Create migrations** for schema changes
3. **Update API endpoints** to handle new data structures

### Environment Configuration
```env
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key

# FastAPI Backend (if running separately)
FASTAPI_URL=http://localhost:8000
```

### Styling & UI
- **Tailwind CSS** for responsive design
- **Inline styles** in HTML files
- **Modular CSS** can be added if needed
- **Dark/Light theme** support ready for implementation

## Browser Compatibility

- Modern browsers with ES6+ support
- Local storage for profile persistence
- Fetch API for data requests
- Chart.js for visualizations

## Development

### Code Organization
- **Frontend**: Modular JavaScript in separate files for maintainability
- **Backend**: Express.js server with authentication and API endpoints
- **Configuration**: Environment variables for sensitive data
- **Styling**: Tailwind CSS with inline styles for rapid development

### Making Changes
1. **Frontend**: Edit module files (`handlers.js`, `renderers.js`, `main.js`, etc.)
2. **Backend**: Modify `server.js` for new routes or authentication logic
3. **Configuration**: Update `config.js` for API endpoints, `.env` for credentials
4. **Testing**: Restart server, refresh browser, check console logs

### Adding New Features
1. Plan the feature and identify required components
2. Update frontend modules and HTML as needed
3. Add backend API endpoints if required
4. Test authentication and authorization
5. Update documentation

## Security Considerations

- **Environment Variables**: Never commit `.env` files to version control
- **Authentication**: Supabase handles secure authentication and session management
- **CORS**: Properly configured for development and production
- **Cookies**: HttpOnly cookies prevent XSS attacks
- **Input Validation**: Server-side validation for all user inputs
- **HTTPS**: Use HTTPS in production environments

## API Reference

### Express Server Endpoints (Frontend)

#### Authentication Routes
- `POST /signup` - User registration with Supabase
- `POST /login` - User authentication with Supabase
- `GET /logout` - Session termination
- `GET /private` - Protected dashboard access (serves HTML)
- `GET /auth-status` - Check authentication status

#### API Proxy Routes
- `POST /api/update-profile` - Proxy to FastAPI profile updates
- `POST /api/goals` - Proxy to FastAPI goals management
- `POST /api/task-done` - Proxy to FastAPI task completion

### FastAPI Backend Endpoints (Backend)

#### Data Retrieval
- `GET /api/tasks` - Retrieve user tasks
- `GET /api/profile` - Retrieve user profile
- `GET /api/goals` - Retrieve user goals

#### Data Modification
- `POST /api/add-task` - Create new task
- `POST /api/task-done` - Update task completion status
- `POST /api/update-profile` - Update user profile
- `POST /api/goals` - Create/update user goals
- `POST /api/create-profile` - Initialize user profile on first login

## Troubleshooting

### Docker Issues

#### Port 3000 Already in Use
```bash
# Find process using port 3000
netstat -ano | findstr :3000

# Kill the process (replace XXXX with actual PID)
taskkill /PID XXXX /F

# Then restart Docker
docker-compose up --build
```

#### Container Won't Start
```bash
# Check container logs
docker-compose logs productiv-app

# Rebuild containers
docker-compose down
docker-compose up --build
```

#### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps

# Check database logs
docker-compose logs productiv_backend_fastapi-db-1
```

### Authentication Issues

#### Login Not Working
- Verify Supabase credentials in `.env` file
- Check browser console for authentication errors
- Ensure Supabase project is properly configured
- Try clearing browser cookies and cache

#### Session Not Persisting
- Verify cookie settings in `server.js`
- Check for httpOnly and secure flags
- Ensure CORS credentials are enabled
- Check JWT token forwarding to FastAPI

### API Issues

#### 404 Errors on API Calls
- Ensure FastAPI backend is running on port 8000
- Check Docker network connectivity (`host.docker.internal`)
- Verify API endpoint URLs in `config.js`

#### Data Not Loading
- Check FastAPI backend logs for errors
- Verify database connections and migrations
- Check browser Network tab for failed requests
- Ensure JWT tokens are being forwarded correctly

#### Task Status Not Updating
- Verify `/api/task-done` proxy endpoint in `server.js`
- Check FastAPI backend for task update logic
- Ensure boolean status conversion (true/false) is working

### Frontend Issues

#### JavaScript Errors
- Check browser console for module loading errors
- Verify file paths in HTML script tags
- Ensure all dependencies are installed: `npm install`

#### UI Not Updating
- Check browser Network tab for API responses
- Verify data format conversion in `main.js`
- Check for JavaScript errors preventing updates

### Database Issues

#### Profile Not Saving
- Check PostgreSQL connection in FastAPI
- Verify SQLAlchemy models are correct
- Check database migration status
- Ensure foreign key relationships are valid

#### Data Not Syncing
- Verify JWT authentication in FastAPI endpoints
- Check user ID extraction from tokens
- Ensure proper database transactions and commits

## Testing

### Test Scripts
- `tests/server_test.js` - API endpoint testing
- `tests/test_login.js` - Authentication testing

### Running Tests
```bash
# Test API endpoints
node tests/server_test.js

# Test login functionality
node tests/test_login.js
```

## Deployment

### Production Considerations
- **Environment Variables**: Use production Supabase credentials
- **HTTPS**: Enable SSL certificates
- **Database**: Use managed PostgreSQL service
- **Monitoring**: Add logging and error tracking
- **Security**: Regular dependency updates and security audits

### Docker Production Setup
```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  frontend:
    image: your-registry/productiv-frontend:latest
    ports:
      - "80:3000"
    environment:
      - NODE_ENV=production
    env_file:
      - .env.prod
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for personal productivity management and educational purposes.

## Support

For issues and questions:
- Check the troubleshooting section above
- Review browser console for errors
- Check Docker container logs
- Verify FastAPI backend is running correctly

