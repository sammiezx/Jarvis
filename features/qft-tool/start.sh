#!/bin/bash
# Start QFT Research Tool — frontend (5003) + backend (3003)

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Kill anything already on our ports
echo "Checking for existing processes..."
for port in 3003 5003; do
  pid=$(lsof -ti :$port 2>/dev/null || netstat -ano 2>/dev/null | grep ":$port " | grep LISTENING | awk '{print $NF}' | head -1)
  if [ -n "$pid" ] && [ "$pid" != "0" ]; then
    echo "Killing process on port $port (PID: $pid)"
    taskkill //F //PID "$pid" 2>/dev/null || kill "$pid" 2>/dev/null
    sleep 1
  fi
done

# Ensure papers directory exists
mkdir -p papers

# Start backend
echo "Starting Python backend on :3003..."
python server/app.py > logs/backend.log 2>&1 &
echo $! > .pid_backend

# Start frontend
echo "Starting React frontend on :5003..."
npx vite --port 5003 > logs/frontend.log 2>&1 &
echo $! > .pid_frontend

sleep 2

echo ""
echo "========================================="
echo "  QFT Research Tool is running!"
echo "  Frontend: http://localhost:5003"
echo "  Backend:  http://localhost:3003"
echo "  Logs:     logs/backend.log"
echo "            logs/frontend.log"
echo "========================================="
echo ""
