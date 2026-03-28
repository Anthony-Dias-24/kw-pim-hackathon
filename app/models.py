import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, Integer, DateTime, JSON
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    raw_description = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    enriched_data = Column(JSON, nullable=True)
    synced = Column(Boolean, default=False)
    woocommerce_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)