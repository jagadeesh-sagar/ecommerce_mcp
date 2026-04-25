"""
tools/orders.py
---------------
MCP tools for orders and payments.
Registered with FastMCP in server.py.

Endpoints (user/urls.py):
  GET   user/order/    → list_orders
  POST  user/order/    → create_order
  GET   user/payment/  → list_payments
  POST  user/payment/  → create_payment

Auth: IsAuthenticatedOrReadOnly (global default)
  GET  → public, but order/payment data is user-scoped on the server
  POST → requires JWT token
"""

from client import api_get, api_post


async def list_orders() -> list:
    """
    Return all orders placed by the authenticated user.

    Maps to:  GET user/order/
    Access:   Authenticated
    """
    return await api_get("user/order/")


async def create_order(
    shipping_address_id: int,
    billing_address_id: int,
    items: list[dict],
    coupon_id: int | None = None,
) -> dict:
    """
    Place a new order.

    Maps to:  POST user/order/
    Access:   Authenticated

    :param shipping_address_id: FK ID of a saved Address (address_type: shipping/both)
    :param billing_address_id:  FK ID of a saved Address (address_type: billing/both)
    :param items: List of order line items.
                  Serializer fields: product, product_variant (optional), quantity.
                  Do NOT send unit_price or total_price — server calculates them.
                  Each item: { "product": <id>, "quantity": <int> }
                           or { "product": <id>, "quantity": <int>, "product_variant": <id> }
    :param coupon_id: FK ID of a marketing.Coupon to apply (optional, gives 10% discount)

    Example:
        items=[{"product": 3, "quantity": 2}]
        items=[{"product": 3, "quantity": 1, "product_variant": 7}]
    """
    payload: dict = {
        "shipping_address": shipping_address_id,
        "billing_address": billing_address_id,
        "items": items,
    }
    if coupon_id is not None:
        payload["coupon"] = coupon_id

    return await api_post("user/order/", payload=payload)


async def list_payments() -> list:
    """
    Return all payment records.

    Maps to:  GET user/payment/
    Access:   Authenticated
    """
    return await api_get("user/payment/")


async def create_payment(payment_method: str) -> dict:
    """
    Record a payment method for an order.

    Maps to:  POST user/payment/
    Access:   Authenticated

    Note: PaymentSerializers only exposes the 'payment_method' field.
          order, amount, transaction_id are managed server-side.

    :param payment_method: One of:
        'cash'           – Cash on Delivery
        'online_banking' – Online Banking
        'credit_card'    – Credit Card
        'debit_card'     – Debit Card
        'upi'            – UPI
        'wallet'         – Wallet
        'gift_card'      – Gift Card
    """
    return await api_post("user/payment/", payload={"payment_method": payment_method})
