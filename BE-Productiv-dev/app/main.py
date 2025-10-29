"""
FastAPI Application for Productivity AI Backend

This is the main application file that initializes the FastAPI app,
sets up middleware, and includes all route modules.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import route modules
from app.routes import tasks, profile, goals, feedback
from app.database.db import engine, Base

# Initialize FastAPI app
app = FastAPI(
    title="Productivity AI Backend",
    description="AI-powered task prioritization and productivity management system",
    version="1.0.0"
)

# ✅ Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict to frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Initialize database tables
Base.metadata.create_all(bind=engine)

# ✅ Include route modules
app.include_router(
    tasks.router,
    prefix="/api",
    tags=["tasks"]
)

app.include_router(
    profile.router,
    prefix="/api",
    tags=["profile"]
)

app.include_router(
    goals.router,
    prefix="/api",
    tags=["goals"]
)

app.include_router(
    feedback.router,
    prefix="/api",
    tags=["feedback"]
)