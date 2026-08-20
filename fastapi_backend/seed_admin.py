"""
Run this once to create your first admin account:

    python seed_admin.py

Then log in via POST /auth/login with the email/password below to get a
JWT for an admin (needed to test the admin-only product endpoints).
"""
from app.database import SessionLocal, Base, engine
from app import models
from app.security import hash_password

Base.metadata.create_all(bind=engine)

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "Admin@123"

db = SessionLocal()
existing = db.query(models.User).filter(models.User.email == ADMIN_EMAIL).first()

if existing:
    print(f"Admin already exists: {ADMIN_EMAIL}")
else:
    admin = models.User(
        name="Admin",
        email=ADMIN_EMAIL,
        password_hash=hash_password(ADMIN_PASSWORD),
        role=models.RoleEnum.admin,
        auth_provider="local",
    )
    db.add(admin)
    db.commit()
    print(f"Admin created -> email: {ADMIN_EMAIL}  password: {ADMIN_PASSWORD}")

db.close()
