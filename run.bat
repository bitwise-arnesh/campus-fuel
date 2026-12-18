@echo off
REM Windows: creates a virtual environment on first run, then starts the app.
cd /d "%~dp0"
if not exist ".venv" (
  py -3 -m venv .venv
  .venv\Scripts\pip install -r requirements.txt
)
.venv\Scripts\streamlit run Home.py --server.port 8501
