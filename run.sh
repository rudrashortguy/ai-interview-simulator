#!/usr/bin/env bash
set -e
kill $(lsof -t -i:8000) 2>/dev/null || true
kill $(lsof -t -i:5173) 2>/dev/null || true

cd "$(dirname "$0")/backend"
pip install -q -r requirements.txt 2>/dev/null
uvicorn main:app --host 0.0.0.0 --port 8000 &
cd "$(dirname "$0")/frontend"
echo "Open http://localhost:5173"
python3 -m http.server 5173 &
trap "kill %1 %2 2>/dev/null" EXIT
wait
