"""
server.py
---------
FastMCP entry point for the ecommerce_mcp server.

Transport: Streamable HTTP  (not stdio)
  This allows the server to run as a container behind Nginx and lets
  FastMCP's get_http_headers() read the per-request Authorization header.

Start locally:  python server.py
In Docker:      CMD ["python", "server.py"]   (see Dockerfile)
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastmcp import FastMCP

# ── Products ──────────────────────────────────────────────────────────────────
from tools.products import (
    list_products, get_product, search_products,
    create_product, get_product_image_upload_url, save_product_image,
    update_product, delete_product,
    list_categories, create_category,
    list_brands,
)

# ── Cart ──────────────────────────────────────────────────────────────────────
from tools.cart import (
    get_cart, add_to_cart, update_cart_item, remove_from_cart,
)

# ── Wishlist ──────────────────────────────────────────────────────────────────
from tools.wishlist import (
    get_wishlist, add_to_wishlist, remove_from_wishlist,
)

# ── Reviews & Q&A ─────────────────────────────────────────────────────────────
from tools.reviews import (
    create_review, update_review, delete_review,
    ask_question, get_seller_question, answer_question,
)

# ── Orders & Payments ─────────────────────────────────────────────────────────
from tools.orders import (
    list_orders, create_order,
    list_payments, create_payment,
)

# ── Addresses ─────────────────────────────────────────────────────────────────
from tools.customers import (
    list_addresses, create_address, update_address,
)

# ── Server ────────────────────────────────────────────────────────────────────
mcp = FastMCP(
    name="ecommerce-mcp",
    instructions=(
        "Tools for managing a Django e-commerce backend (chatram.in). "
        "Authentication: the user's JWT token is automatically read from the "
        "Authorization: Bearer <token> header sent by the frontend chatbot. "
        "Public tools (no login needed): list_products, get_product, "
        "search_products, list_categories, list_brands, ask_question. "
        "All write operations and user-specific reads (cart, orders, wishlist, "
        "addresses, reviews) require the user to be logged in."
    ),
)

# Products
mcp.tool()(list_products)
mcp.tool()(get_product)
mcp.tool()(search_products)
mcp.tool()(create_product)
mcp.tool()(get_product_image_upload_url)
mcp.tool()(save_product_image)
mcp.tool()(update_product)
mcp.tool()(delete_product)
mcp.tool()(list_categories)
mcp.tool()(create_category)
mcp.tool()(list_brands)

# Cart
mcp.tool()(get_cart)
mcp.tool()(add_to_cart)
mcp.tool()(update_cart_item)
mcp.tool()(remove_from_cart)

# Wishlist
mcp.tool()(get_wishlist)
mcp.tool()(add_to_wishlist)
mcp.tool()(remove_from_wishlist)

# Reviews & Q&A
mcp.tool()(create_review)
mcp.tool()(update_review)
mcp.tool()(delete_review)
mcp.tool()(ask_question)
mcp.tool()(get_seller_question)
mcp.tool()(answer_question)

# Orders & Payments
mcp.tool()(list_orders)
mcp.tool()(create_order)
mcp.tool()(list_payments)
mcp.tool()(create_payment)

# Addresses
mcp.tool()(list_addresses)
mcp.tool()(create_address)
mcp.tool()(update_address)

if __name__ == "__main__":
    # Streamable HTTP transport — runs as a proper HTTP server.
    # Deployed at:  https://mcp.chatram.in/
    # Nginx (mcp.chatram.in server block) proxies all traffic to this container.
    # get_http_headers() reads Authorization: Bearer <JWT> per-request.
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=8001,
        path="/",           # root path — the subdomain IS the MCP server
    )
