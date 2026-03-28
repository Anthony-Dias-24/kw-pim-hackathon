import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

# Groq client — free tier, no billing required
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def enrich_product(name: str, raw_description: str, price: float) -> dict:
    prompt = f"""You are a product data enrichment AI for an ecommerce PIM system.

Product Name: {name}
Raw Description: {raw_description}
Price: {price}

Return ONLY valid JSON in this exact format, no other text:
{{
  "description": "SEO-optimized product description, 2-3 sentences, highlight benefits and features",
  "category": "single most relevant ecommerce category",
  "attributes": {{
    "material": "primary material",
    "usage": "primary use case",
    "target_audience": "who this is for"
  }},
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
}}"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a product data enrichment AI. Always respond with valid JSON only. No explanation, no markdown, no backticks."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        response_format={"type": "json_object"}
    )

    raw = response.choices[0].message.content
    print(f"[AI RAW] {raw}")
    return json.loads(raw)