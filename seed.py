"""
Seed script — populates the database with demo data.

Usage:
    python seed.py

Creates:
    - 1 admin user   (admin@mao.dev / Admin1234!)
    - 1 customer     (customer@mao.dev / Customer1234!)
    - 4 categories
    - 8 products
"""

import app.models  # noqa: registers all models
from app.core.security import hash_password
from app.database import Base, SessionLocal, engine
from app.models.category import Category
from app.models.product import Product
from app.models.user import User, UserRole

Base.metadata.create_all(bind=engine)


def seed() -> None:
    db = SessionLocal()

    # ── Users ────────────────────────────────────────────────────────────────
    if not db.query(User).filter(User.email == "admin@mao.dev").first():
        db.add(User(
            email="admin@mao.dev",
            hashed_password=hash_password("Admin1234!"),
            full_name="MAO Admin",
            role=UserRole.ADMIN,
        ))

    if not db.query(User).filter(User.email == "customer@mao.dev").first():
        db.add(User(
            email="customer@mao.dev",
            hashed_password=hash_password("Customer1234!"),
            full_name="Demo Customer",
        ))

    db.commit()

    # ── Categories ───────────────────────────────────────────────────────────
    category_data = [
        ("Electronics", "Smartphones, laptops, and accessories"),
        ("Clothing", "Men's and women's fashion"),
        ("Books", "Technical, fiction, and reference books"),
        ("Home & Garden", "Furniture, tools, and décor"),
    ]
    categories: dict[str, Category] = {}
    for name, desc in category_data:
        cat = db.query(Category).filter(Category.name == name).first()
        if not cat:
            cat = Category(name=name, description=desc)
            db.add(cat)
            db.flush()
        categories[name] = cat

    db.commit()

    # ── Products ─────────────────────────────────────────────────────────────
    product_data = [
        ("MacBook Pro 14\"", "Apple M3 chip, 16 GB RAM, 512 GB SSD", 1999.99, 5, "Electronics"),
        ("iPhone 15 Pro", "A17 Pro chip, 256 GB, Titanium finish", 1099.99, 12, "Electronics"),
        ("AirPods Pro 2", "Active noise cancellation, USB-C case", 249.99, 30, "Electronics"),
        ("Premium Cotton T-Shirt", "100% organic cotton, 5 colors available", 29.99, 100, "Clothing"),
        ("Slim Fit Chinos", "Stretch fabric, multiple colors, sizes 28-40", 59.99, 60, "Clothing"),
        ("Clean Code", "Robert C. Martin — A Handbook of Agile Software Craftsmanship", 39.99, 25, "Books"),
        ("Designing Data-Intensive Applications", "Martin Kleppmann — 1st edition", 54.99, 15, "Books"),
        ("Ergonomic Desk Chair", "Lumbar support, adjustable armrests, mesh back", 349.99, 8, "Home & Garden"),
    ]
    for name, desc, price, stock, cat_name in product_data:
        if not db.query(Product).filter(Product.name == name).first():
            db.add(Product(
                name=name,
                description=desc,
                price=price,
                stock=stock,
                category_id=categories[cat_name].id,
            ))

    db.commit()
    db.close()
    print("✅  Seed complete!")
    print("   Admin:    admin@mao.dev     / Admin1234!")
    print("   Customer: customer@mao.dev  / Customer1234!")


if __name__ == "__main__":
    seed()
