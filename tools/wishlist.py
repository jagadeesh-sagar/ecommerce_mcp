"""
tools/wishlist.py
-----------------
MCP tools for wishlist operations.
Registered with FastMCP in server.py.

Endpoints (user/urls.py):
  GET    user/whishlist/          → get_wishlist
  POST   user/whishlist/?q=<id>   → add_to_wishlist
  DELETE user/whishlist/?q=<id>   → remove_from_wishlist

All endpoints require authentication (IsAuthenticated).
Note: Django spells it 'whishlist' — kept as-is to match the URL.
"""

from client import api_get, api_post, api_delete


async def get_wishlist() -> list:
    """
    Return all products in the authenticated user's wishlist.

    Maps to:  GET user/whishlist/
    Access:   Authenticated
    """
    return await api_get("user/whishlist/")


async def add_to_wishlist(product_id: int) -> dict:
    """
    Add a product to the authenticated user's wishlist.

    Maps to:  POST user/whishlist/?q=<product_id>
    Access:   Authenticated

    :param product_id: ID of the product to save
    """
    return await api_post(f"user/whishlist/?q={product_id}", payload={})


async def remove_from_wishlist(product_id: int) -> dict:
    """
    Remove a product from the authenticated user's wishlist.

    Maps to:  DELETE user/whishlist/?q=<product_id>
    Access:   Authenticated

    :param product_id: ID of the product to remove
    """
    return await api_delete(f"user/whishlist/?q={product_id}")
