"""
tools/products.py
-----------------
Plain async functions for product operations.
These are imported and registered with the FastMCP server in server.py.

Endpoint map (from user/urls.py  →  ecommerce/urls.py prefix: user/):
  GET  user/products/              → list_products
  GET  user/product/detail/<pk>    → get_product
  GET  user/product/search/        → search_products  (?ct= &n= &b= &p=)
  POST user/product/create/        → create_product   (auth: Seller only)
  GET  user/product/image/<pk>     → get_product_image_upload_url
  POST user/product/image/<pk>     → save_product_image

⚠️  update_product / delete_product:
    No PATCH/DELETE product endpoints exist yet in Django.
    Add them in user/views.py + user/urls.py (stubs at bottom of this file).
"""

from client import api_get, api_post, api_patch, api_delete


# ── 1. List all products (public) ───────────────────────────────────────────

async def list_products() -> list:
    """
    Return all active products.

    Maps to:  GET user/products/
    Access:   Public (no auth required)
    """
    return await api_get("user/products/", require_auth=False)


# ── 2. Get a single product by ID (public) ──────────────────────────────────

async def get_product(product_id: int) -> dict:
    """
    Fetch full details of a single product.

    Maps to:  GET user/product/detail/<pk>
    Access:   Public (no auth required)

    :param product_id: Primary key of the product
    """
    return await api_get(f"user/product/detail/{product_id}", require_auth=False)


# ── 3. Search / filter products (public) ────────────────────────────────────

async def search_products(
    category: str | None = None,
    name: str | None = None,
    brand: str | None = None,
    price: int | None = None,
) -> list:
    """
    Search products using one or more optional filters.

    Maps to:  GET user/product/search/
    Access:   Public

    Query params (all optional):
        category  – filter by category name (partial match) → Django param: ct
        name      – filter by product name  (partial match) → Django param: n
        brand     – filter by brand name    (partial match) → Django param: b
        price     – approximate price; server returns ±1000 range → Django param: p

    Returns all products when called with no arguments.
    """
    params: dict = {}
    if category:
        params["ct"] = category
    if name:
        params["n"] = name
    if brand:
        params["b"] = brand
    if price is not None:
        params["p"] = str(price)

    return await api_get("user/product/search/", params=params, require_auth=False)


# ── 4. Create a product (authenticated Seller only) ─────────────────────────

async def create_product(
    product_name: str,
    base_price: float,
    category: str,
    brand: str,
    description: str = "",
    stock_qty: int = 0,
    sku: str | None = None,
    is_active: bool = True,
    variants: list[dict] | None = None,
) -> dict:
    """
    Create a new product listing.

    Maps to:  POST user/product/create/
    Access:   Authenticated Seller only
              (seller FK is resolved from request.user on the server)

    Required:
        product_name – product name  (serializer field: product_name → source: name)
        base_price   – e.g. 499.99
        category     – EXACT category name string e.g. "Electronics"
                       (SlugRelatedField — use list_categories() to see valid names)
        brand        – EXACT brand name string e.g. "Samsung"
                       (SlugRelatedField — use list_brands() to see valid names)

    Optional:
        description  – long text description
        stock_qty    – initial stock (ignored if variants provided;
                       server auto-sums variant stock_qty values)
        sku          – unique stock-keeping-unit code
        is_active    – publicly visible (default True)
        variants     – list of variant dicts, each containing:
                       { "color": "Red",   ← optional
                         "size": "M",      ← optional
                         "price": "499.99",
                         "stock_qty": 10,
                         "sku": "SKU-RED-M" }

    Side effect: server publishes an AWS SNS notification on creation.
    """
    payload: dict = {
        "product_name": product_name,
        "base_price": str(base_price),
        "category": category,
        "brand": brand,
        "description": description,
        "stock_qty": stock_qty,
        "is_active": is_active,
    }
    if sku:
        payload["sku"] = sku
    if variants:
        payload["variants"] = variants

    return await api_post("user/product/create/", payload=payload)


# ── 5. Get S3 pre-signed URL for product image upload (auth required) ────────

async def get_product_image_upload_url(
    product_id: int,
    file_name: str,
    file_type: str,
) -> dict:
    """
    Generate a pre-signed AWS S3 URL to upload a product image or video (Step 1/2).

    Maps to:  GET user/product/image/<pk>
    Access:   Authenticated Seller only

    :param product_id: Product to attach the media to
    :param file_name:  e.g. "front-view.jpg"
    :param file_type:  "images" or "videos"

    Returns: upload_url, file_url, bucket, key
    """
    return await api_get(
        f"user/product/image/{product_id}",
        params={"file_name": file_name, "file_type": file_type},
    )


# ── 6. Save product image URL after S3 upload (auth required) ───────────────

async def save_product_image(
    product_id: int,
    image_url: str,
    alt_text: str = "",
    video_url: str = "",
    is_primary: bool = False,
    display_order: int = 0,
) -> dict:
    """
    Persist a product image/video URL after front-end has uploaded it to S3 (Step 2/2).

    Maps to:  POST user/product/image/<pk>
    Access:   Authenticated Seller only
    """
    # Serializer fields: image_url, alt_text, video_url, is_primary, display_order
    # product FK is NOT in serializer — it is set via the <pk> in the URL on the server
    return await api_post(f"user/product/image/{product_id}", payload={
        "image_url": image_url,
        "alt_text": alt_text,
        "video_url": video_url,
        "is_primary": is_primary,
        "display_order": display_order,
    })


# ── 7. Update product  ⚠️  ENDPOINT MISSING IN DJANGO ───────────────────────

async def update_product(
    product_id: int,
    name: str | None = None,
    description: str | None = None,
    base_price: float | None = None,
    category_id: int | None = None,
    brand_id: int | None = None,
    stock_qty: int | None = None,
    sku: str | None = None,
    is_active: bool | None = None,
) -> dict:
    """
    Partially update an existing product.

    ⚠️  Add to user/views.py first:
        class ProductUpdateView(generics.UpdateAPIView):
            queryset = models.Product.objects.all()
            serializer_class = serializers.ProductCreateSerializers
            permission_classes = [IsAuthenticated]
            http_method_names = ['patch']
            lookup_field = 'pk'
        product_update = ProductUpdateView.as_view()

    ⚠️  Add to user/urls.py:
        path('product/update/<int:pk>', views.product_update, name='product-update'),

    Maps to:  PATCH user/product/update/<pk>  (once added)
    """
    payload: dict = {}
    if name is not None:        payload["name"] = name
    if description is not None: payload["description"] = description
    if base_price is not None:  payload["base_price"] = str(base_price)
    if category_id is not None: payload["category"] = category_id
    if brand_id is not None:    payload["brand"] = brand_id
    if stock_qty is not None:   payload["stock_qty"] = stock_qty
    if sku is not None:         payload["sku"] = sku
    if is_active is not None:   payload["is_active"] = is_active

    return await api_patch(f"user/product/update/{product_id}", payload=payload)


# ── 9. List categories (public) ─────────────────────────────────────────────

async def list_categories() -> list:
    """
    Return all product categories.

    Maps to:  GET user/product/categories/
    Access:   Public
    """
    return await api_get("user/product/categories/", require_auth=False)


# ── 10. Create category (auth) ───────────────────────────────────────────────

async def create_category(
    name: str,
    description: str = "",
    origin: str = "",
    parent_id: int | None = None,
) -> dict:
    """
    Create a new product category.

    Maps to:  POST user/product/categories/
    Access:   Authenticated

    Serializer fields: name, parent, origin, description

    :param name:        Unique category name (required)
    :param description: Short description (optional)
    :param origin:      Country/region of origin (optional)
    :param parent_id:   PK of parent Category for subcategories (optional)
    """
    payload: dict = {
        "name": name,
        "description": description,
        "origin": origin,
    }
    if parent_id is not None:
        payload["parent"] = parent_id
    return await api_post("user/product/categories/", payload=payload)


# ── 11. List brands (public) ─────────────────────────────────────────────────

async def list_brands() -> list:
    """
    Return all brands.

    Maps to:  GET user/brand/
    Access:   Public
    """
    return await api_get("user/brand/", require_auth=False)


# ── 12. Delete product  ⚠️  ENDPOINT MISSING IN DJANGO ───────────────────────

async def delete_product(product_id: int) -> dict:
    """
    Delete a product by its ID.

    ⚠️  Add to user/views.py first:
        class ProductDeleteView(generics.DestroyAPIView):
            queryset = models.Product.objects.all()
            permission_classes = [IsAuthenticated]
            lookup_field = 'pk'
        product_delete = ProductDeleteView.as_view()

    ⚠️  Add to user/urls.py:
        path('product/delete/<int:pk>', views.product_delete, name='product-delete'),

    Maps to:  DELETE user/product/delete/<pk>  (once added)
    """
    return await api_delete(f"user/product/delete/{product_id}")
