#!/bin/bash
set -e

export PYTHONPATH=/app

echo "Waiting for postgres..."
for i in {1..30}; do
  if pg_isready -h postgres -p 5432 -U flowpilot > /dev/null 2>&1; then
    echo "Postgres is ready!"
    break
  fi
  echo "Attempt $i: Postgres is unavailable - sleeping"
  sleep 2
done

echo "Running database migrations..."
alembic upgrade head

echo "Starting application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
