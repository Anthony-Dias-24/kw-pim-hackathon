from fastapi import FastAPI
from app.database import engine, Base
from app.routes import products

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Powered PIM System by Anthony Dias",
    description="Product Information Management with AI enrichment and WooCommerce sync",
    version="1.0.0"
)

app.include_router(products.router, prefix="/products", tags=["Products"])


@app.get("/")
def root():
    return {"message": "PIM System running. Visit /docs for API reference."}