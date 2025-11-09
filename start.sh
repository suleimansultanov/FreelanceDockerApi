#!/bin/bash
set -e

echo "Waiting for database to be ready..."
python wait_for_db.py

echo "Initializing database..."
# Try to run migrations first
if alembic upgrade head 2>/dev/null; then
    echo "✅ Migrations applied successfully"
else
    echo "⚠️  No migrations found or migration failed. Creating tables directly..."
    python init_db.py
fi

echo "Starting application..."
exec uvicorn main:app --host 0.0.0.0 --port 8000 --log-level info

