"""Central settings for the Campus Fuel prototype.

Everything here can be overridden with environment variables, so you never
need to edit code to change the Swiggy endpoint or the local callback URL.
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "campus_fuel.db"
AUTH_PATH = DATA_DIR / "swiggy_auth.json"  # holds the OAuth client id + tokens (local only)

# Swiggy MCP (Builders Club). One endpoint per server: /food, /im, /dineout, /scenes
MCP_BASE = os.getenv("SWIGGY_MCP_BASE", "https://mcp.swiggy.com").rstrip("/")
SERVER_PATHS = {"food": "food", "instamart": "im", "dineout": "dineout", "scenes": "scenes"}

# OAuth redirect. It must match exactly what is registered with Swiggy. Use the
# address you open the app on (http://localhost is allowed for development).
APP_URL = os.getenv("CAMPUS_FUEL_APP_URL", "http://localhost:8501").rstrip("/")
REDIRECT_URI = APP_URL + "/"

# "demo" runs on simulated Swiggy responses; "live" calls the real Swiggy MCP.
DEFAULT_MODE = os.getenv("CAMPUS_FUEL_MODE", "demo").lower()

# Planning assumptions copied from the pitch deck (slide 4). They are assumptions, not Swiggy data.
ASSUMPTIONS = {
    "basket": 350.0,        # student basket, Rs
    "margin": 0.077,        # contribution-margin proxy (Swiggy Q2 FY27 food delivery, % of GOV)
    "other_cost": 5.0,      # other variable cost per order, Rs
    "reward": 10.0,         # Rs per eligible completed order
    "desk_cost": 600.0,     # Rs per drop if the desk is paid
    "setup_cost": 13200.0,  # Rs one-time pilot setup
    "cart_cap": 1000.0,     # Builders Club v1 cart cap, Rs
}
