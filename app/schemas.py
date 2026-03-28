from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ProductCreate(BaseModel):
    name: str
    raw_description: str
    price: float


class ProductResponse(BaseModel):
    id: str
    name: str
    raw_description: str
    price: float
    enriched_data: Optional[Any] = None
    synced: bool
    woocommerce_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True