"""
tools/cart.py
-------------
MCP tools for cart operations.
Registered with FastMCP in server.py.

Endpoints (user/urls.py):
  GET    user/cart/   → get_cart
  POST   user/cart/   → add_to_cart
  PATCH  user/cart/   → update_cart_item
  DELETE user/cart/   → remove_from_cart  (?product=&variant=)

All endpoints require authentication (IsAuthenticated).
"""

from client import api_get, api_post, api_patch, api_delete


async def get_cart() -> list:
    """
    Return all items in the authenticated user's cart.

    Maps to:  GET user/cart/
    Access:   Authenticated
    """
    return await api_get("user/cart/")


async def add_to_cart(
    product_id: int,
    quantity: int = 1,
    variant_id: int | None = None,
) -> dict:
    """
    Add a product to the cart (or increase quantity if already present).

    Maps to:  POST user/cart/
    Access:   Authenticated

    :param product_id:  ID of the product to add
    :param quantity:    Number of units (default 1)
    :param variant_id:  ID of a specific ProductVariant (optional)
    """
    payload: dict = {
        "product": product_id,
        "quantity": quantity,
    }
    if variant_id is not None:
        payload["product_variant"] = variant_id
    return await api_post("user/cart/", payload=payload)


async def update_cart_item(
    product_id: int,
    quantity: int,
    variant_id: int | None = None,
) -> dict:
    """
    Update the quantity of an existing cart item.
    Pass quantity < 0 to remove the item entirely.

    Maps to:  PATCH user/cart/
    Access:   Authenticated

    :param product_id:  ID of the product in the cart
    :param quantity:    New quantity (use negative to remove)
    :param variant_id:  ID of the ProductVariant if applicable
    """
    payload: dict = {
        "product": product_id,
        "quantity": quantity,
    }
    if variant_id is not None:
        payload["product_variant"] = variant_id
    return await api_patch("user/cart/", payload=payload)


async def remove_from_cart(
    product_id: int,
    variant_id: int = 0,
) -> dict:
    """
    Remove a specific item from the cart entirely.

    Maps to:  DELETE user/cart/?product=<id>&variant=<id>
    Access:   Authenticated

    :param product_id:  ID of the product to remove
    :param variant_id:  ID of the variant (pass 0 if no variant)
    """
    return await api_delete(f"user/cart/?product={product_id}&variant={variant_id}")
