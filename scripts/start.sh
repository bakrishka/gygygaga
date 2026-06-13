#!/bin/bash
echo "🚀 Запуск Currency Exchange API..."

cd "$(dirname "$0")/.."
source venv/bin/activate

export DEBUG=False
export HOST=0.0.0.0
export PORT=8000

uvicorn app.main:app --host $HOST --port $PORT --workers 4 --log-level info