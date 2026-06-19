"""
client.py
---------
Shared async httpx helpers for the ecommerce_mcp server.

Auth strategy  (per-request, priority order):
  1. Authorization: Bearer <token>   — sent by the React chatbot frontend
  2. Cookie: access=<token>          — if browser forwards cookies directly
  3. API_TOKEN env var               — local dev / CLI scripts only (empty in prod)

How it works:
  When the React chatbot makes a request to the MCP server it includes the
  user's JWT in the Authorization header:
      Authorization: Bearer eyJhbGci...
  FastMCP's get_http_headers() reads these headers from the active HTTP request.
  We then forward the token to Django as a cookie (how Django expects it):
      Cookie: access=eyJhbGci...
  Django validates it and scopes the response to request.user automatically.

Pagination:
  DRF paginated envelope  { count, next, previous, results }
  is automatically unwrapped — tools always receive a plain list.
"""

import httpx
from config import DJANGO_BASE_URL, API_TOKEN, TIMEOUT

try:
    from fastmcp.server.dependencies import get_http_headers
    _HAS_HTTP_HEADERS = True
except ImportError:
    _HAS_HTTP_HEADERS = False


# ---------------------------------------------------------------------------
# Per-request token resolution
# ---------------------------------------------------------------------------

def _resolve_token() -> str | None:
    """
    Resolve the calling user's JWT access token from the current MCP request.

    Priority:
      1. Authorization: Bearer <token>   (standard — sent by React chatbot)
      2. Cookie: access=<token>          (if browser forwards cookies directly)
      3. API_TOKEN env var               (local dev / admin scripts fallback)

    Returns None if no token is found (public endpoints are still fine).
    """
    if _HAS_HTTP_HEADERS:
        try:
            headers = get_http_headers()   # dict of lowercase header names

            # 1. Standard Bearer token (preferred method)
            auth = headers.get("authorization", "")
            if auth.lower().startswith("bearer "):
                token = auth.split(" ", 1)[1].strip()
                if token:
                    return token

            # 2. Cookie: access=<token> forwarded directly by browser
            cookie_header = headers.get("cookie", "")
            for part in cookie_header.split(";"):
                name, _, value = part.strip().partition("=")
                if name.strip() == "access" and value.strip():
                    return value.strip()

        except Exception:
            pass  # stdio transport, test context, or no active request — fall through

    # 3. Env var fallback (intentionally empty in production Docker)
    return API_TOKEN or None


def _build_auth_headers(token: str | None) -> dict:
    """
    Build HTTP headers for a request to the Django backend.
    Django reads the JWT from the 'access' cookie (set by UserLoginView /
    _set_auth_cookies).
    """
    headers = {
        "Content-Type": "application/json",
        "Accept":        "application/json",
    }
    if token:
        headers["Cookie"] = f"access={token}"
    return headers


# ---------------------------------------------------------------------------
# Shared base httpx client
# Auth headers are NOT baked in here — they are injected per-request below.
# ---------------------------------------------------------------------------

_http = httpx.AsyncClient(
    base_url=DJANGO_BASE_URL,
    timeout=TIMEOUT,
)


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

class APIError(Exception):
    """Raised when the Django backend returns a non-2xx response."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail      = detail
        super().__init__(f"HTTP {status_code}: {detail}")


class AuthError(Exception):
    """Raised when a protected endpoint is called without a token."""


def _raise_for_status(response: httpx.Response) -> None:
    if response.is_error:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text or "Unknown error"
        raise APIError(response.status_code, detail)


def _unwrap(data) -> list | dict:
    """
    DRF PageNumberPagination wraps results like:
        { "count": 10, "next": "...", "previous": null, "results": [...] }
    Unwrap and return just the list so every tool gets a consistent type.
    Pass non-paginated responses through unchanged.
    """
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    return data


# ---------------------------------------------------------------------------
# Request helpers — token is resolved dynamically on every call
# ---------------------------------------------------------------------------

async def api_get(
    path: str,
    params: dict | None = None,
    require_auth: bool = True,
) -> list | dict:
    """GET — unwraps paginated responses automatically."""
    token = _resolve_token()
    if require_auth and not token:
        raise AuthError(
            "You are not logged in. Please log in on the website first."
        )
    response = await _http.get(
        path,
        params=params,
        headers=_build_auth_headers(token),
    )
    _raise_for_status(response)
    return _unwrap(response.json())


async def api_post(path: str, payload: dict | None = None) -> list | dict:
    """POST — always requires authentication."""
    token = _resolve_token()
    if not token:
        raise AuthError(
            "You are not logged in. Please log in on the website first."
        )
    response = await _http.post(
        path,
        json=payload or {},
        headers=_build_auth_headers(token),
    )
    _raise_for_status(response)
    return _unwrap(response.json())


async def api_patch(path: str, payload: dict | None = None) -> list | dict:
    """PATCH — always requires authentication."""
    token = _resolve_token()
    if not token:
        raise AuthError(
            "You are not logged in. Please log in on the website first."
        )
    response = await _http.patch(
        path,
        json=payload or {},
        headers=_build_auth_headers(token),
    )
    _raise_for_status(response)
    return _unwrap(response.json())


async def api_delete(path: str) -> list | dict:
    """DELETE — handles 204 No Content gracefully. Always requires auth."""
    token = _resolve_token()
    if not token:
        raise AuthError(
            "You are not logged in. Please log in on the website first."
        )
    response = await _http.delete(
        path,
        headers=_build_auth_headers(token),
    )
    _raise_for_status(response)
    if response.status_code == 204 or not response.content:
        return {"message": "deleted successfully"}
    return _unwrap(response.json())
