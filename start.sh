#!/usr/bin/env bash
# Boot Jarvis.
#   ./start.sh
set -e

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

cat <<'EOF'

   ░░░░  ░░░  ░░░░░  ░░  ░░ ░░ ░░░░
   ▒▒▒▒  ▒▒▒  ▒▒▒▒▒  ▒▒  ▒▒ ▒▒ ▒▒
      ▓  ▓▓▓▓ ▓▓ ▓▓  ▓▓  ▓▓ ▓▓ ▓▓▓▓
      █  █████ █████  ██  █  █ ██
   ████  █   █ █   █   ████   █ ████

           research agent · booting

EOF

if [ ! -f jarvis/.env ]; then
    echo "  ERROR: jarvis/.env is missing."
    echo "  Run: cp jarvis/.env.example jarvis/.env  and fill in your API keys."
    exit 1
fi

if ! command -v python >/dev/null 2>&1; then
    echo "  ERROR: 'python' is not on PATH."
    exit 1
fi

exec python jarvis/main.py
