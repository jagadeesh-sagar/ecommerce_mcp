"""
config.py
---------
Central configuration for the ecommerce_mcp server.
All values can be overridden via environment variables.
"""

import os

# Base URL of your Django / REST backend (no trailing slash)
DJANGO_BASE_URL: str = os.getenv("DJANGO_BASE_URL", "http://127.0.0.1:8000/")

# Bearer token sent in every outgoing request
# API_TOKEN: str = os.getenv("API_TOKEN", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc1NDc4MzYxLCJpYXQiOjE3NzU0Nzc0NjEsImp0aSI6IjAzM2NhOTU1ODJlNzQwNDZhMDJjM2MxZDQ0ZmY2OWFlIiwidXNlcl9pZCI6IjEiLCJyb2xlX21vZGVsIjoiYnV5ZXIifQ.8vvO4ILPzy8evcbcy6TQtkc6HpnIjY4M6uRWoZkeJ8M")

API_TOKEN=' eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2ODMzNTY1LCJpYXQiOjE3NzU1Mzc1NjUsImp0aSI6IjZiOGJkNDczZjhjMjQxZmM4NjZkZDNmZTZhNGZiNjllIiwidXNlcl9pZCI6IjEiLCJyb2xlX21vZGVsIjoic2VsbGVyIn0.vVQODuk4xTzYdPuiGHfYbyEpF6o_iLVEJPmJt6ApEqU'
# Default request timeout in seconds
TIMEOUT: float = float(os.getenv("REQUEST_TIMEOUT", "20"))


print(API_TOKEN,TIMEOUT)