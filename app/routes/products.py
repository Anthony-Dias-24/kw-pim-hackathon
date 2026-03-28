import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate
from app.services.ai_service import enrich_product
from app.services.woo_service import create_woocommerce_product

router = APIRouter()


@router.post("", status_code=201)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(
        id=str(uuid.uuid4()),
        name=payload.name,
        raw_description=payload.raw_description,
        price=payload.price
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    print(f"[CREATE] Product created: {product.id}")
    return {"id": product.id, "status": "created"}


@router.post("/{id}/enrich")
def enrich_product_endpoint(id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    try:
        enriched = enrich_product(
            name=product.name,
            raw_description=product.raw_description,
            price=product.price
        )
    except Exception as e:
        print(f"[AI ERROR] {e}")
        raise HTTPException(status_code=500, detail=f"AI enrichment failed: {str(e)}")

    product.enriched_data = enriched
    db.commit()
    db.refresh(product)

    print(f"[ENRICH] Product {id} enriched successfully")
    return {
        "id": product.id,
        "description": enriched.get("description"),
        "category": enriched.get("category"),
        "attributes": enriched.get("attributes"),
        "tags": enriched.get("tags")
    }


@router.post("/{id}/sync")
def sync_product(id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Block sync if not enriched
    if not product.enriched_data:
        raise HTTPException(
            status_code=400,
            detail="Product must be enriched before syncing. Call /enrich first."
        )

    try:
        wc_id = create_woocommerce_product(product)
    except Exception as e:
        print(f"[WOO ERROR] {e}")
        raise HTTPException(status_code=500, detail=f"WooCommerce sync failed: {str(e)}")

    product.woocommerce_id = wc_id
    product.synced = True
    db.commit()

    print(f"[SYNC] Product {id} synced to WooCommerce as ID {wc_id}")
    return {"status": "synced", "woocommerce_id": wc_id}


@router.get("")
def get_products(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "raw_description": p.raw_description,
            "price": p.price,
            "enriched_data": p.enriched_data,
            "synced": p.synced,
            "woocommerce_id": p.woocommerce_id
        }
        for p in products
    ]