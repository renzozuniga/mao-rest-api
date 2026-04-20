"""
Pytest configuration and shared fixtures.

All tests use an in-memory SQLite database via StaticPool so that:
- No files are left on disk after the test run
- All sessions share the same underlying connection (required for in-memory SQLite)
- The DB is wiped clean between every test via the autouse `reset_db` fixture
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: registers all models with Base.metadata
from app.core.security import hash_password
from app.database import Base, get_db
from app.main import app
from app.models.user import User, UserRole

# ── Test database setup ───────────────────────────────────────────────────────

TEST_DATABASE_URL = "sqlite://"  # pure in-memory

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


# ── Autouse: wipe all rows between tests ─────────────────────────────────────

@pytest.fixture(autouse=True)
def reset_db():
    """Truncate all tables before each test to guarantee isolation."""
    yield
    db = TestingSessionLocal()
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()
    db.close()


# ── Core fixtures ─────────────────────────────────────────────────────────────

@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db():
    """Direct database session — useful for creating test data imperatively."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


# ── User helpers ──────────────────────────────────────────────────────────────

def _make_user(
    db,
    email: str,
    password: str,
    full_name: str,
    role: UserRole = UserRole.CUSTOMER,
) -> User:
    user = User(
        email=email,
        hashed_password=hash_password(password),
        full_name=full_name,
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _login(client: TestClient, email: str, password: str) -> str:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


# ── Shared user / token fixtures ──────────────────────────────────────────────

@pytest.fixture
def admin_user(db):
    return _make_user(db, "admin@test.com", "adminpass123", "Admin User", UserRole.ADMIN)


@pytest.fixture
def customer_user(db):
    return _make_user(db, "customer@test.com", "customerpass123", "Customer User")


@pytest.fixture
def admin_token(client, admin_user) -> str:
    return _login(client, "admin@test.com", "adminpass123")


@pytest.fixture
def customer_token(client, customer_user) -> str:
    return _login(client, "customer@test.com", "customerpass123")


# ── Domain data fixtures ──────────────────────────────────────────────────────

@pytest.fixture
def sample_category(db, admin_user):
    from app.models.category import Category

    cat = Category(name="Electronics", description="Electronic devices")
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@pytest.fixture
def sample_product(db, sample_category):
    from app.models.product import Product

    product = Product(
        name="Laptop",
        description="A powerful laptop",
        price=999.99,
        stock=10,
        category_id=sample_category.id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
