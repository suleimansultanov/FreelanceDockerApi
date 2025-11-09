"""
Wait for database to be ready before starting the application.
"""
import os
import time
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

def wait_for_db():
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/freelanceDb")
    max_retries = 30
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            engine = create_engine(database_url, pool_pre_ping=True)
            with engine.begin() as conn:
                result = conn.execute(text("SELECT 1"))
                result.fetchone()
            print("✅ Database is ready!")
            engine.dispose()
            return True
        except (OperationalError, Exception) as e:
            retry_count += 1
            if retry_count >= max_retries:
                print(f"❌ Database connection failed after {max_retries} attempts: {e}")
                sys.exit(1)
            print(f"⏳ Waiting for database... ({retry_count}/{max_retries})")
            time.sleep(2)
    
    return False

if __name__ == "__main__":
    wait_for_db()

