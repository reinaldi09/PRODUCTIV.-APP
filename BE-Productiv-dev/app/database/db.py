import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/productivity_db")
# DATABASE_URL = "postgresql://postgres:[YOUR-PASSWORD]@db.trcozurolmtvxpkqiwhd.supabase.co:5432/postgres"
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()