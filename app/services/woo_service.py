import os
import requests
from dotenv import load_dotenv

load_dotenv()

WC_URL = os.getenv("WC_URL")
WC_CONSUMER_KEY = os.getenv("WC_CONSUMER_KEY")
WC_CONSUMER_SECRET = os.getenv("WC_CONSUMER_SECRET")


def create_woocommerce_product(product) -> int:
    """
    Push enriched product to WooCommerce via REST API.
    Returns WooCommerce product ID on success.
    """
    enriched = product.enriched_data

    # Format tags: [{"name": "tag1"}, {"name": "tag2"}]
    tags = [{"name": tag} for tag in enriched.get("tags", [])]

    # Format categories: [{"name": "Footwear"}]
    category = enriched.get("category", "General")
    categories = [{"name": category}]

    # Format attributes for WooCommerce
    raw_attributes = enriched.get("attributes", {})
    attributes = [
        {
            "name": key.replace("_", " ").title(),
            "options": [str(value)],
            "visible": True
        }
        for key, value in raw_attributes.items()
    ]

    # Build WooCommerce payload — price MUST be string
    payload = {
        "name": product.name,
        "type": "simple",
        "regular_price": str(int(product.price)),
        "description": enriched.get("description", ""),
        "categories": categories,
        "tags": tags,
        "attributes": attributes
    }

    print(f"[WOO] Pushing product: {product.name}")

    endpoint = f"{WC_URL}/wp-json/wc/v3/products"

    response = requests.post(
        endpoint,
        params={
            "consumer_key": WC_CONSUMER_KEY,
            "consumer_secret": WC_CONSUMER_SECRET
        },
        json=payload,
        timeout=10
    )

    print(f"[WOO] Status: {response.status_code}")
    print(f"[WOO] Response: {response.text[:500]}")

    if response.status_code not in (200, 201):
        raise Exception(f"WooCommerce error {response.status_code}: {response.text[:300]}")

    return response.json()["id"]