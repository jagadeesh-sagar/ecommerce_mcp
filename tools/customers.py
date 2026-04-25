"""
tools/customers.py
------------------
MCP tools for address management.
Registered with FastMCP in server.py.

Endpoints (user/urls.py):
  GET   user/address/  → list_addresses
  POST  user/address/  → create_address
  PATCH user/address/  → update_address

All endpoints are user-scoped (server filters by request.user).
Auth: IsAuthenticatedOrReadOnly (global default) — write ops need JWT.
"""

from client import api_get, api_post, api_patch


async def list_addresses() -> list:
    """
    Return all saved addresses for the authenticated user.

    Maps to:  GET user/address/
    Access:   Authenticated
    """
    return await api_get("user/address/")


async def create_address(
    city: str,
    state: str,
    country: str,
    phone_number: str,
    address_type: str = "both",
    house_no: str = "",
    street: str = "",
    postal_code: int = 0,
) -> dict:
    """
    Save a new delivery/billing address for the authenticated user.

    Maps to:  POST user/address/
    Access:   Authenticated

    :param city:         City name (required)
    :param state:        State / province (required)
    :param country:      Country name (required)
    :param phone_number: Contact number for this address (required)
    :param address_type: 'shipping' | 'billing' | 'both'  (default 'both')
    :param house_no:     Flat / house number (optional)
    :param street:       Street / area name (optional)
    :param postal_code:  PIN / ZIP code (optional)
    """
    return await api_post("user/address/", payload={
        "city": city,
        "state": state,
        "country": country,
        "phone_number": phone_number,
        "address_type": address_type,
        "house_no": house_no,
        "street": street,
        "postal_code": postal_code,
    })


async def update_address(
    city: str | None = None,
    state: str | None = None,
    country: str | None = None,
    phone_number: str | None = None,
    address_type: str | None = None,
    house_no: str | None = None,
    street: str | None = None,
    postal_code: int | None = None,
    is_default: bool | None = None,
) -> dict:
    """
    Partially update the authenticated user's address.

    Maps to:  PATCH user/address/
    Access:   Authenticated

    Note: the Django view patches the user's address without a pk —
    it targets whichever address exists for the user. Pass only
    the fields you want to change.
    """
    payload: dict = {}
    if city is not None:         payload["city"] = city
    if state is not None:        payload["state"] = state
    if country is not None:      payload["country"] = country
    if phone_number is not None: payload["phone_number"] = phone_number
    if address_type is not None: payload["address_type"] = address_type
    if house_no is not None:     payload["house_no"] = house_no
    if street is not None:       payload["street"] = street
    if postal_code is not None:  payload["postal_code"] = postal_code
    if is_default is not None:   payload["is_default"] = is_default

    return await api_patch("user/address/", payload=payload)
