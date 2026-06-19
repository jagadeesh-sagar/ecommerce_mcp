"""
config.py
---------
Central configuration for the ecommerce_mcp server.
All values can be overridden via environment variables.

Auth note:
  In production the JWT token is resolved per-request from the incoming
  HTTP Authorization header — API_TOKEN is intentionally left empty.
  Set API_TOKEN only for local dev / CLI scripts.
"""

import os

# Base URL of your Django / REST backend.
# In Docker: use internal service name  →  http://backend:8000/
# Locally:   use the public URL         →  https://api.chatram.in/
DJANGO_BASE_URL: str = os.getenv("DJANGO_BASE_URL", "https://api.chatram.in/")

# Fallback token — used ONLY for local dev / CLI scripts.
# Leave empty in production; the real token comes from request headers.
API_TOKEN: str = os.getenv("API_TOKEN", "")

# Default request timeout in seconds
TIMEOUT: float = float(os.getenv("REQUEST_TIMEOUT", "20"))