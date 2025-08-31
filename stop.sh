#!/bin/bash
set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# If pid file exists, try to stop that PID
if [ -f ".app_pid" ]; then
  PID=$(cat .app_pid)
  if kill -0 "$PID" 2>/dev/null; then
    kill "$PID"
    sleep 1
    # if still alive, force kill
    if kill -0 "$PID" 2>/dev/null; then
      kill -9 "$PID" 2>/dev/null || true
    fi
    rm -f .app_pid
    echo "✅ Stopped app (PID: $PID)."
    exit 0
  else
    echo "⚠️ PID $PID not running. Removing stale .app_pid."
    rm -f .app_pid
  fi
fi

# Fallback: try to find process listening on port 5000
if command -v lsof >/dev/null 2>&1; then
  PID=$(lsof -t -i:5000 2>/dev/null || true)
  if [ -n "$PID" ]; then
    kill "$PID" 2>/dev/null || true
    echo "✅ Stopped app (PID: $PID via lsof)."
    exit 0
  fi
else
  echo "Note: 'lsof' not found. Install with: sudo apt install lsof"
fi

echo "ℹ️ No Flask server found running on port 5000."
