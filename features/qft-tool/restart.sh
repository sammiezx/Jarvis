#!/bin/bash
# Restart QFT Research Tool

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "Restarting QFT Research Tool..."
bash stop.sh
sleep 1
bash start.sh
