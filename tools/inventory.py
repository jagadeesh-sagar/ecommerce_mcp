"""
tools/inventory.py
------------------
Plain async functions for stock / inventory operations.
Registered with FastMCP in server.py.

Note: Your Django project has an inventory/ app.
These endpoints will be updated once you share inventory/urls.py.
Current paths are placeholders — swap them when you have the real URLs.
"""

from client import api_get, api_post, api_patch


async def get_stock(product_id: int) -> dict:
    """
    Return current stock level for a given product.

    Maps to:  GET inventory/stock/<pk>/   ← update path once confirmed
    Access:   Authenticated (Seller)
    """
    return await api_get(f"inventory/stock/{product_id}/")


async def list_low_stock(threshold: int = 10) -> dict:
    """
    List all products whose stock level is at or below the given threshold.

    Maps to:  GET inventory/low-stock/?threshold=<n>   ← update path once confirmed
    Access:   Authenticated (Seller)
    """
    return await api_get("inventory/low-stock/", params={"threshold": threshold})


async def adjust_stock(product_id: int, delta: int, reason: str = "") -> dict:
    """
    Adjust stock for a product by `delta` units.

    Positive delta = restock, negative = deduct.
    `reason` is an optional note (e.g. 'manual correction', 'damaged goods').

    Maps to:  POST inventory/adjust/   ← update path once confirmed
    """
    return await api_post("inventory/adjust/", payload={
        "product_id": product_id,
        "delta": delta,
        "reason": reason,
    })


async def set_stock(product_id: int, quantity: int) -> dict:
    """
    Set the absolute stock quantity for a product (useful after a physical stock-take).

    Maps to:  PATCH inventory/stock/<pk>/   ← update path once confirmed
    """
    return await api_patch(f"inventory/stock/{product_id}/", payload={"quantity": quantity})
