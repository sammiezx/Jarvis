#!/bin/bash
# Stop QFT Research Tool

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "Stopping QFT Research Tool..."

# Kill by saved PIDs
for f in .pid_backend .pid_frontend; do
  if [ -f "$f" ]; then
    pid=$(cat "$f")
    if [ -n "$pid" ]; then
      echo "Killing $f (PID: $pid)"
      taskkill //F //PID "$pid" 2>/dev/null || kill "$pid" 2>/dev/null
    fi
    rm -f "$f"
  fi
done

# Also kill anything still on our ports
for port in 3003 5003; do
  pid=$(lsof -ti :$port 2>/dev/null || netstat -ano 2>/dev/null | grep ":$port " | grep LISTENING | awk '{print $NF}' | head -1)
  if [ -n "$pid" ] && [ "$pid" != "0" ]; then
    echo "Killing remaining process on port $port (PID: $pid)"
    taskkill //F //PID "$pid" 2>/dev/null || kill "$pid" 2>/dev/null
  fi
done

echo "Stopped."
