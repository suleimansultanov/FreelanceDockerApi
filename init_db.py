"""
Database initialization script.
Creates tables if they don't exist (fallback if migrations haven't been run).
"""
import os
import sys
from sqlalchemy import create_engine, inspect
from models.base import Base
from models.user import User
from models.task import Task
from models.message import Message

def init_db():
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/freelanceDb")
    engine = create_engine(database_url)
    
    # Check if tables exist
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    required_tables = ["users", "tasks", "messages"]
    missing_tables = [table for table in required_tables if table not in existing_tables]
    
    if missing_tables:
        print(f"Creating missing tables: {', '.join(missing_tables)}")
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
    else:
        print("✅ All database tables already exist.")

if __name__ == "__main__":
    init_db()

