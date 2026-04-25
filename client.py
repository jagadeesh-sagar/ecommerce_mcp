"""
client.py
---------
Shared async httpx client (cookie-based auth)
"""

import httpx
from config import DJANGO_BASE_URL, API_TOKEN, TIMEOUT
API_TOKEN='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzc2ODMzNTY1LCJpYXQiOjE3NzU1Mzc1NjUsImp0aSI6IjZiOGJkNDczZjhjMjQxZmM4NjZkZDNmZTZhNGZiNjllIiwidXNlcl9pZCI6IjEiLCJyb2xlX21vZGVsIjoic2VsbGVyIn0.vVQODuk4xTzYdPuiGHfYbyEpF6o_iLVEJPmJt6ApEqU'


# ---------------------------------------------------------------------------
# HEADERS
# ---------------------------------------------------------------------------
def get_headers():
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "role_model": "seller",
    }

    # 🔥 Attach cookie manually (most reliable way)
    if API_TOKEN:
        headers["Cookie"] = f"access={API_TOKEN}"
    print(headers)

    return headers


# ---------------------------------------------------------------------------
# SHARED CLIENT
# ---------------------------------------------------------------------------
http = httpx.AsyncClient(
    base_url=DJANGO_BASE_URL,
    headers=get_headers(),   # ✅ always fresh headers
    timeout=TIMEOUT,
)

print("Client initialized with headers:", get_headers())


# ---------------------------------------------------------------------------
# ERROR HANDLING
# ---------------------------------------------------------------------------
class APIError(Exception):
    """Raised when backend returns non-2xx response."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"HTTP {status_code}: {detail}")


def _raise_for_status(response: httpx.Response) -> None:
    if response.is_error:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text or "Unknown error"

        raise APIError(response.status_code, detail)


# ---------------------------------------------------------------------------
# REQUEST HELPERS
# ---------------------------------------------------------------------------
async def api_get(path: str, params: dict | None = None):
    response = await http.get(path, params=params)
    _raise_for_status(response)
    print(response.json())
    return response.json()


async def api_post(path: str, payload: dict | None = None):
    response = await http.post(path, json=payload or {})
    _raise_for_status(response)
    return response.json()


async def api_patch(path: str, payload: dict | None = None):
    response = await http.patch(path, json=payload or {})
    _raise_for_status(response)
    return response.json()


async def api_delete(path: str):
    response = await http.delete(path)
    _raise_for_status(response)
    return response.json()


