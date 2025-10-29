#!/usr/bin/env python3
"""
Database Initialization Script

This script initializes the database by creating all tables and performing
any necessary migrations or cleanup operations.
"""

import sys
import os

# Add the project root directory to the path to import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from app.database.db import SessionLocal, engine, Base
from app.database.model import ProfileUser, TaskUser
from sqlalchemy import text

def init_db():
    """Create all tables if they don't exist and clean up old schema"""
    try:
        # Drop the old task_user_score table if it exists (due to schema changes)
        with engine.connect() as conn:
            conn.execute(text("DROP TABLE IF EXISTS task_user_score CASCADE"))
            conn.commit()
            print("🗑️ Dropped old task_user_score table if it existed")

        # Drop all tables and recreate them (for clean slate)
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully")

    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        raise

def main():
    """Main function to run database initialization"""
    print("🚀 Initializing database...")
    init_db()
    print("🎉 Database initialization complete!")

if __name__ == "__main__":
    main()