#!/usr/bin/env bash
# Mac / Linux: creates a virtual environment on first run, then starts the app.
set -e
cd "$(dirname "$0")"
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
fi
.venv/bin/streamlit run Home.py --server.port 8501
