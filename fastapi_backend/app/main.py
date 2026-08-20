from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app import models  # noqa: F401  (import so tables are registered on Base)
from app.routers import auth, products, cart, checkout, orders, webhooks

# Creates SQLite tables automatically on first run.
# For a production DB (Postgres/MySQL), swap DATABASE_URL in .env and use
# Alembic migrations instead of create_all.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart E-Commerce Platform - FastAPI Backend",
    description="User APIs, cart, orders, and Stripe payments "
                 "(Day 1: auth + RBAC | Day 2: catalog + cart | Day 3: checkout + payments)",
    version="0.3.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(checkout.router)
app.include_router(orders.router)
app.include_router(webhooks.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "fastapi_backend", "docs": "/docs"}
