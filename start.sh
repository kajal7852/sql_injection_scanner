#!/bin/bash
set -e

# Change to script directory (project root)
PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# Activate virtualenv if present
if [ -f ".venv/bin/activate" ]; then
  source .venv/bin/activate
fi

# Ensure logs folder exists
mkdir -p logs

# If already running, show message and exit
if [ -f ".app_pid" ]; then
  OLD_PID=$(cat .app_pid)
  if kill -0 "$OLD_PID" 2>/dev/null; then
    echo "App already running (PID: $OLD_PID). Use ./stop.sh first if you want to restart."
    exit 0
  else
    echo "Removing stale .app_pid (PID $OLD_PID not running)."
    rm -f .app_pid
  fi
fi

# Start the app in background, redirect output to logs/app.log
nohup python app.py > logs/app.log 2>&1 &

PID=$!
echo $PID > .app_pid
echo "✅ Started app (PID: $PID)"
echo "Logs: $PROJECT_DIR/logs/app.log"
echo "Open: http://127.0.0.1:5000"
