"""
Run this once to load sample products across a few categories, so the
Day 2 filtering endpoints (category / price range / popularity / stock)
have something meaningful to filter against.

    python seed_products.py
"""
from app.database import SessionLocal, Base, engine
from app import models

Base.metadata.create_all(bind=engine)

SAMPLE_PRODUCTS = [
    {"name": "Wireless Mouse", "description": "Ergonomic 2.4GHz wireless mouse", "price": 19.99, "stock": 100, "category": "electronics", "popularity": 12, "images": ""},
    {"name": "Mechanical Keyboard", "description": "RGB backlit mechanical keyboard", "price": 49.99, "stock": 60, "category": "electronics", "popularity": 30, "images": ""},
    {"name": "Bluetooth Headphones", "description": "Over-ear noise-cancelling headphones", "price": 79.99, "stock": 0, "category": "electronics", "popularity": 45, "images": ""},
    {"name": "Smart Watch", "description": "Fitness tracker with heart-rate monitor", "price": 129.99, "stock": 35, "category": "electronics", "popularity": 20, "images": ""},
    {"name": "Yoga Mat", "description": "Non-slip 6mm exercise mat", "price": 24.99, "stock": 80, "category": "fitness", "popularity": 15, "images": ""},
    {"name": "Dumbbell Set", "description": "Adjustable 20kg dumbbell set", "price": 89.99, "stock": 10, "category": "fitness", "popularity": 8, "images": ""},
    {"name": "Water Bottle", "description": "Insulated 1L steel water bottle", "price": 14.99, "stock": 150, "category": "fitness", "popularity": 25, "images": ""},
    {"name": "Coffee Mug", "description": "Ceramic 350ml coffee mug", "price": 9.99, "stock": 200, "category": "home", "popularity": 5, "images": ""},
    {"name": "Desk Lamp", "description": "LED desk lamp with adjustable brightness", "price": 29.99, "stock": 0, "category": "home", "popularity": 10, "images": ""},
    {"name": "Laptop Stand", "description": "Adjustable aluminum laptop stand", "price": 34.99, "stock": 50, "category": "electronics", "popularity": 18, "images": ""},
]

db = SessionLocal()

created = 0
for data in SAMPLE_PRODUCTS:
    existing = db.query(models.Product).filter(models.Product.name == data["name"]).first()
    if existing:
        continue
    db.add(models.Product(**data))
    created += 1

db.commit()
db.close()

print(f"Seeded {created} new product(s). Run again anytime — existing products by name are skipped.")
