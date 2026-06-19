import asyncio
import httpx
from config import DJANGO_BASE_URL, API_TOKEN, TIMEOUT

BASE_URL = DJANGO_BASE_URL.rstrip("/") + "/"
PRODUCTS_PATH = "user/products/"

# Token comes from config.py → env var API_TOKEN.
# To test locally:  API_TOKEN=<your_token> python test_products.py

def get_headers():
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "role_model": "seller",
    }
    if API_TOKEN:
        headers["Cookie"] = f"access={API_TOKEN}"
    print(headers)
    return headers


async def test_list_products():
    print("\n=== Cookie Header Auth Test ===\n")

    async with httpx.AsyncClient(
        base_url=BASE_URL,
        headers=get_headers(),
        timeout=TIMEOUT
    ) as client:

        response = await client.get(PRODUCTS_PATH)

        print("Status:", response.status_code)
        print("Response:", response.text[:500])


if __name__ == "__main__":
    asyncio.run(test_list_products())