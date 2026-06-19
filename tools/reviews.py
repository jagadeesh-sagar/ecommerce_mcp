"""
tools/reviews.py
----------------
MCP tools for reviews and Q&A operations.
Registered with FastMCP in server.py.

Endpoints (user/urls.py):
  POST   user/product/detail/review/?q=<id>  → create_review
  PATCH  user/product/detail/review/?q=<id>  → update_review
  DELETE user/product/detail/review/?q=<id>  → delete_review

  GET    user/product/seller-ans/<pk>         → get_seller_question
  PATCH  user/product/seller-ans/<pk>         → answer_question  (Seller only)

  POST   user/product/customer-qxn/?q=<id>   → ask_question

Auth:
  create/update/delete review  → IsAuthenticated
  get/answer seller question   → IsAuthenticated (Seller)
  ask_question                 → public (no explicit permission_classes)
"""

from client import api_get, api_post, api_patch, api_delete


# ── Reviews ───────────────────────────────────────────────────────────────────

async def create_review(
    product_id: int,
    rating: int,
    review_text: str = "",
    review_image: str = "",
    review_video: str = "",
) -> dict:
    """
    Post a review for a product.

    Maps to:  POST user/product/detail/review/?q=<product_id>
    Access:   Authenticated

    :param product_id:   ID of the product being reviewed
    :param rating:       Score from 1 (worst) to 5 (best)
    :param review_text:  Written review body
    :param review_image: URL of an uploaded review image (optional)
    :param review_video: URL of an uploaded review video (optional)
    """
    payload: dict = {"rating": rating}
    if review_text:
        payload["review_text"] = review_text
    if review_image:
        payload["review_image"] = review_image
    if review_video:
        payload["review_video"] = review_video

    return await api_post(
        f"user/product/detail/review/?q={product_id}",
        payload=payload,
    )


async def update_review(
    product_id: int,
    rating: int | None = None,
    review_text: str | None = None,
    review_image: str | None = None,
    review_video: str | None = None,
) -> dict:
    """
    Update the authenticated user's existing review for a product.

    Maps to:  PATCH user/product/detail/review/?q=<product_id>
    Access:   Authenticated

    Only pass the fields you want to change.
    """
    payload: dict = {}
    if rating is not None:
        payload["rating"] = rating
    if review_text is not None:
        payload["review_text"] = review_text
    if review_image is not None:
        payload["review_image"] = review_image
    if review_video is not None:
        payload["review_video"] = review_video

    return await api_patch(
        f"user/product/detail/review/?q={product_id}",
        payload=payload,
    )


async def delete_review(product_id: int) -> dict:
    """
    Delete the authenticated user's review for a product.

    Maps to:  DELETE user/product/detail/review/?q=<product_id>
    Access:   Authenticated

    :param product_id: ID of the product whose review should be removed
    """
    return await api_delete(f"user/product/detail/review/?q={product_id}")


# ── Q&A ───────────────────────────────────────────────────────────────────────

async def ask_question(product_id: int, question: str) -> dict:
    """
    Post a customer question about a product.

    Maps to:  POST user/product/customer-qxn/?q=<product_id>
    Access:   Public

    :param product_id: ID of the product being asked about
    :param question:   The question text
    """
    return await api_post(
        f"user/product/customer-qxn/?q={product_id}",
        payload={"question": question},
    )


async def get_seller_question(qna_id: int) -> dict:
    """
    Retrieve a specific customer Q&A entry (Seller view — sees only their own products' questions).

    Maps to:  GET user/product/seller-ans/<pk>
    Access:   Authenticated (Seller only)

    :param qna_id: ID of the QnA record
    """
    return await api_get(f"user/product/seller-ans/{qna_id}")


async def answer_question(qna_id: int, answer: str) -> dict:
    """
    Post or update the seller's answer to a customer question.

    Maps to:  PATCH user/product/seller-ans/<pk>
    Access:   Authenticated (Seller only)

    :param qna_id:  ID of the QnA record to answer
    :param answer:  The seller's answer text
    """
    # SellerAnswersSerializers fields: answer, product, question (id is read-only)
    # is_answered is set automatically in serializer.update() — do NOT send it
    return await api_patch(
        f"user/product/seller-ans/{qna_id}",
        payload={"answer": answer},
    )
